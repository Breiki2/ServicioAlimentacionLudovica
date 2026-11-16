"""Pruebas del calendario de autorizaciones y del modo solo lectura."""

from datetime import date, datetime, time, timedelta

import pytest

from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models import (
    Estado, Pedido, Personal, Sector, Solicitud, TipoComida, TipoMenu,
    TipoPersonal,
)

RUTA_FECHAS = "/api/authorization-dates"
RUTA_LISTADO = "/api/authorizations"
HOY = date.today()


@pytest.fixture
def datos_calendario(app, usuarios_api):
    """Pedidos de ayer, hoy y mañana en dos sectores y tres estados."""
    sectores = [Sector(nombre=n, descripcion=n) for n in ("Guardia", "Lab")]
    comida = TipoComida(nombre="Almuerzo")
    menu = TipoMenu(nombre="General")
    tipo = TipoPersonal(nombre="Personal Fijo")
    estados = {n: Estado(nombre=n) for n in (
        "Confirmado", "Autorizado", "Rechazado"
    )}
    persona = Personal(
        dni=30111222, nombre="Ana", apellido="Paz",
        tipo_personal=tipo, tipo_menu=menu, sector=sectores[0],
    )
    db.session.add_all([*sectores, comida, menu, *estados.values(), persona])
    db.session.flush()
    especificaciones = [
        (-1, 0, "Autorizado"),
        (0, 0, "Confirmado"),
        (0, 1, "Confirmado"),
        (0, 1, "Rechazado"),
        (1, 0, "Confirmado"),
    ]
    pedidos = []
    for dias, sector, estado in especificaciones:
        pedido = Pedido(
            fecha_pedido=datetime.combine(
                HOY + timedelta(days=dias), time.min
            ),
            sector_id=sectores[sector].id,
            tipo_comida_id=comida.id,
            estado_id=estados[estado].id,
            usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
        )
        db.session.add(pedido)
        db.session.flush()
        db.session.add(Solicitud(
            pedido_id=pedido.id, personal_id=persona.id,
            tipo_menu_id=menu.id,
        ))
        pedidos.append(pedido)
    # Un pedido sin solicitudes activas no cuenta como día con datos.
    vacio = Pedido(
        fecha_pedido=datetime.combine(HOY + timedelta(days=2), time.min),
        sector_id=sectores[0].id, tipo_comida_id=comida.id,
        estado_id=estados["Confirmado"].id,
        usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
    )
    db.session.add(vacio)
    db.session.commit()
    return {"sectores": sectores, "pedidos": pedidos}


def _rango(desde=-7, hasta=7):
    """Devuelve un rango relativo a hoy en formato de la API."""
    return {
        "fecha_desde": (HOY + timedelta(days=desde)).isoformat(),
        "fecha_hasta": (HOY + timedelta(days=hasta)).isoformat(),
    }


def _get(app, usuarios_api, bearer_headers, ruta, filtros,
         rol=ROL_SERVICIO_ALIMENTACION):
    """Consulta una ruta con el token del rol indicado."""
    return app.test_client().get(
        ruta, query_string=filtros,
        headers=bearer_headers(usuarios_api[rol]),
    )


def test_fechas_cuenta_pedidos_por_estado(
    app, usuarios_api, bearer_headers, datos_calendario,
):
    """Solo devuelve días con pedidos y discrimina su estado."""
    respuesta = _get(
        app, usuarios_api, bearer_headers, RUTA_FECHAS, _rango()
    )
    assert respuesta.status_code == 200
    assert respuesta.json == {
        "hoy": HOY.isoformat(),
        "fechas": [
            {"fecha": (HOY - timedelta(days=1)).isoformat(),
             "pendientes": 0, "autorizados": 1, "rechazados": 0},
            {"fecha": HOY.isoformat(),
             "pendientes": 2, "autorizados": 0, "rechazados": 1},
            {"fecha": (HOY + timedelta(days=1)).isoformat(),
             "pendientes": 1, "autorizados": 0, "rechazados": 0},
        ],
    }


def test_fechas_respeta_rango_sector_y_estado(
    app, usuarios_api, bearer_headers, datos_calendario,
):
    """Los filtros opcionales reducen los días y las cantidades."""
    filtros = {
        **_rango(0, 0),
        "sector_id": str(datos_calendario["sectores"][1].id),
    }
    respuesta = _get(app, usuarios_api, bearer_headers, RUTA_FECHAS, filtros)
    assert respuesta.json["fechas"] == [{
        "fecha": HOY.isoformat(),
        "pendientes": 1, "autorizados": 0, "rechazados": 1,
    }]

    filtros = {**_rango(), "estado": "confirmado"}
    respuesta = _get(app, usuarios_api, bearer_headers, RUTA_FECHAS, filtros)
    assert [dia["fecha"] for dia in respuesta.json["fechas"]] == [
        HOY.isoformat(), (HOY + timedelta(days=1)).isoformat(),
    ]
    assert all(dia["rechazados"] == 0 for dia in respuesta.json["fechas"])


def test_fechas_sin_pedidos_devuelve_lista_vacia(
    app, usuarios_api, bearer_headers, datos_calendario,
):
    """Un rango sin datos no es un error."""
    respuesta = _get(
        app, usuarios_api, bearer_headers, RUTA_FECHAS, _rango(30, 40)
    )
    assert respuesta.status_code == 200
    assert respuesta.json["fechas"] == []


@pytest.mark.parametrize(
    "filtros,campo",
    [
        ({}, "fecha_desde"),
        ({"fecha_desde": "2026-11-01"}, "fecha_hasta"),
        ({"fecha_desde": "2026-11-10", "fecha_hasta": "2026-11-01"},
         "fecha_hasta"),
        ({"fecha_desde": "2026-1-01", "fecha_hasta": "2026-11-01"},
         "fecha_desde"),
        ({"fecha_desde": "2025-01-01", "fecha_hasta": "2026-11-01"},
         "fecha_hasta"),
        ({**_rango(), "fecha": "2026-11-01"}, "fecha"),
        ({**_rango(), "page": "2"}, "page"),
        ({**_rango(), "estado": "otro"}, "estado"),
        ({**_rango(), "sector_id": "abc"}, "sector_id"),
        ({**_rango(), "desconocido": "1"}, "desconocido"),
    ],
)
def test_fechas_rechaza_filtros_invalidos(
    app, usuarios_api, bearer_headers, filtros, campo,
):
    """Rango ausente, invertido, extenso o filtros ajenos responden 400."""
    respuesta = _get(app, usuarios_api, bearer_headers, RUTA_FECHAS, filtros)
    assert respuesta.status_code == 400
    assert campo in respuesta.json["errores"]


@pytest.mark.parametrize(
    "rol", [ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_ADMINISTRADOR]
)
def test_fechas_solo_para_servicio_de_alimentacion(
    app, usuarios_api, bearer_headers, rol,
):
    """Los demás roles reciben 403 antes de validar filtros."""
    respuesta = _get(
        app, usuarios_api, bearer_headers, RUTA_FECHAS, {}, rol=rol
    )
    assert respuesta.status_code == 403


def test_listado_marca_dias_anteriores_como_solo_lectura(
    app, usuarios_api, bearer_headers, datos_calendario,
):
    """Los pedidos de días previos llegan marcados como solo lectura."""
    respuesta = _get(
        app, usuarios_api, bearer_headers, RUTA_LISTADO, _rango()
    )
    assert respuesta.status_code == 200
    solo_lectura = {
        pedido["fecha_pedido"][:10]: pedido["solo_lectura"]
        for pedido in respuesta.json["pedidos"]
    }
    assert solo_lectura == {
        (HOY - timedelta(days=1)).isoformat(): True,
        HOY.isoformat(): False,
        (HOY + timedelta(days=1)).isoformat(): False,
    }
