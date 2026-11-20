"""Pruebas del calendario de autorizaciones y del modo solo lectura."""

from datetime import datetime, timedelta

import pytest
from sqlalchemy import select

from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
    ZONA_HOSPITAL,
)
from core.database import db
from core.models import (
    Autorizacion, Estado, Pedido, Personal, Sector, Solicitud, TipoComida,
    TipoMenu, TipoPersonal,
)

RUTA_FECHAS = "/api/authorization-dates"
RUTA_LISTADO = "/api/authorizations"
HOY = datetime.now(ZONA_HOSPITAL).date()


@pytest.fixture
def datos_calendario(app, usuarios_api):
    """Pedidos de ayer, hoy y mañana en tres sectores y tres estados.

    Hay un único pedido por sector y fecha, como exige el modelo.
    """
    sectores = [
        Sector(nombre=n, descripcion=n) for n in ("Guardia", "Lab", "Cocina")
    ]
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
        (0, 2, "Rechazado"),
        (1, 0, "Confirmado"),
    ]
    pedidos = []
    for dias, sector, estado in especificaciones:
        pedido = Pedido(
            fecha_pedido=HOY + timedelta(days=dias),
            sector_id=sectores[sector].id,
            estado_id=estados[estado].id,
            usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
        )
        db.session.add(pedido)
        db.session.flush()
        db.session.add(Solicitud(
            pedido_id=pedido.id, personal_id=persona.id,
            tipo_comida_id=comida.id, tipo_menu_id=menu.id,
        ))
        pedidos.append(pedido)
    # Un pedido sin solicitudes activas no cuenta como día con datos.
    vacio = Pedido(
        fecha_pedido=HOY + timedelta(days=2),
        sector_id=sectores[0].id,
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
        "sector_id": str(datos_calendario["sectores"][2].id),
    }
    respuesta = _get(app, usuarios_api, bearer_headers, RUTA_FECHAS, filtros)
    assert respuesta.json["fechas"] == [{
        "fecha": HOY.isoformat(),
        "pendientes": 0, "autorizados": 0, "rechazados": 1,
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


@pytest.fixture
def datos_filtros(app, usuarios_api):
    """Pedidos de hoy en dos sectores y comidas, con menús y condiciones.

    Pedido 0 (Guardia, Almuerzo, Confirmado): General Regular y Celíaco
    Excepción. Pedido 1 (Lab, Cena, Autorizado): General Excepción.
    Pedido 2 (Cocina, Almuerzo, Rechazado): Celíaco Regular.
    """
    sectores = [
        Sector(nombre=n, descripcion=n) for n in ("Guardia", "Lab", "Cocina")
    ]
    comidas = [TipoComida(nombre=n) for n in ("Almuerzo", "Cena")]
    menus = [TipoMenu(nombre=n) for n in ("General", "Celíaco")]
    tipo = TipoPersonal(nombre="Residente")
    estados = {n: Estado(nombre=n) for n in (
        "Confirmado", "Autorizado", "Rechazado"
    )}
    personas = [
        Personal(
            dni=30222000 + i, nombre="Ana", apellido=str(i),
            tipo_personal=tipo, tipo_menu=menus[0],
        )
        for i in range(2)
    ]
    db.session.add_all([
        *sectores, *comidas, *menus, tipo, *estados.values(), *personas,
    ])
    db.session.flush()
    especificaciones = [
        (0, 0, "Confirmado", [(0, False), (1, True)]),
        (1, 1, "Autorizado", [(0, True)]),
        (2, 0, "Rechazado", [(1, False)]),
    ]
    pedidos = []
    for sector, comida, estado, solicitudes in especificaciones:
        pedido = Pedido(
            fecha_pedido=HOY,
            sector_id=sectores[sector].id,
            estado_id=estados[estado].id,
            usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
        )
        db.session.add(pedido)
        db.session.flush()
        for indice, (menu, excepcion) in enumerate(solicitudes):
            db.session.add(Solicitud(
                pedido_id=pedido.id, personal_id=personas[indice].id,
                tipo_comida_id=comidas[comida].id,
                tipo_menu_id=menus[menu].id, estado=excepcion,
            ))
        pedidos.append(pedido)
    db.session.commit()
    return {
        "pedidos": [pedido.id for pedido in pedidos],
        "sector_id": {"guardia": sectores[0].id, "lab": sectores[1].id},
        "tipo_comida_id": {"almuerzo": comidas[0].id, "cena": comidas[1].id},
        "tipo_menu_id": {"general": menus[0].id, "celiaco": menus[1].id},
    }


def _ids_listados(app, usuarios_api, bearer_headers, datos, filtros):
    """Devuelve los índices de fixture de los pedidos listados."""
    filtros = {
        campo: str(datos[campo][valor]) if campo in datos else valor
        for campo, valor in filtros.items()
    }
    respuesta = _get(
        app, usuarios_api, bearer_headers, RUTA_LISTADO,
        {"fecha": HOY.isoformat(), **filtros},
    )
    assert respuesta.status_code == 200, respuesta.json
    return sorted(
        datos["pedidos"].index(pedido["id"])
        for pedido in respuesta.json["pedidos"]
    )


@pytest.mark.parametrize(
    "filtros,esperados",
    [
        ({}, [0, 1]),
        ({"sector_id": "lab"}, [1]),
        ({"tipo_comida_id": "almuerzo"}, [0]),
        ({"tipo_menu_id": "celiaco"}, [0]),
        ({"condicion": "regular"}, [0]),
        ({"condicion": "excepcion"}, [0, 1]),
        ({"condicion": "todas"}, [0, 1]),
        ({"estado": "rechazado"}, [2]),
        ({"estado": "confirmado"}, [0]),
        ({"sector_id": "lab", "condicion": "excepcion"}, [1]),
        ({"estado": "rechazado", "tipo_menu_id": "celiaco",
          "condicion": "regular"}, [2]),
        # Menú y condición se cumplen en la misma solicitud.
        ({"tipo_menu_id": "general", "condicion": "excepcion"}, [1]),
        ({"tipo_menu_id": "celiaco", "condicion": "excepcion"}, [0]),
        ({"sector_id": "guardia", "tipo_comida_id": "cena"}, []),
        # Comida, menú y condición se evalúan sobre la misma solicitud.
        ({"tipo_comida_id": "almuerzo", "condicion": "excepcion"}, [0]),
        ({"tipo_comida_id": "cena", "condicion": "regular"}, []),
    ],
)
def test_listado_combina_filtros(
    app, usuarios_api, bearer_headers, datos_filtros, filtros, esperados,
):
    """Cada filtro reduce el listado y todos se combinan entre sí."""
    assert _ids_listados(
        app, usuarios_api, bearer_headers, datos_filtros, filtros
    ) == esperados


def test_busqueda_nominada_combinada_en_listado_y_calendario(
    app, usuarios_api, bearer_headers, datos_filtros,
):
    """DNI, nombre y apellido deben coincidir sobre una misma solicitud."""
    filtros = {"dni": "222001", "nombre": " aNA ", "apellido": "1"}
    assert _ids_listados(app, usuarios_api, bearer_headers, datos_filtros, filtros) == [0]
    assert _ids_listados(
        app, usuarios_api, bearer_headers, datos_filtros, {**filtros, "apellido": "0"}
    ) == []
    respuesta = _get(app, usuarios_api, bearer_headers, RUTA_FECHAS, {**_rango(), **filtros})
    assert respuesta.json["fechas"] == [{
        "fecha": HOY.isoformat(), "pendientes": 1, "autorizados": 0, "rechazados": 0,
    }]


@pytest.mark.parametrize(
    "parametros,campo",
    [({"dni": "12x"}, "dni"), ({"orden": "otro"}, "orden"), ({"direccion": "otra"}, "direccion")],
)
def test_listado_rechaza_busqueda_u_orden_invalidos(
    app, usuarios_api, bearer_headers, parametros, campo,
):
    """La API valida los filtros y las columnas de orden permitidas."""
    respuesta = _get(app, usuarios_api, bearer_headers, RUTA_LISTADO, parametros)
    assert respuesta.status_code == 400
    assert campo in respuesta.json["errores"]


def test_listado_informa_regulares_y_excepciones(
    app, usuarios_api, bearer_headers, datos_filtros,
):
    """Las cantidades pedidas discriminan la condición de cada solicitud."""
    respuesta = _get(
        app, usuarios_api, bearer_headers, RUTA_LISTADO,
        {"fecha": HOY.isoformat(), "estado": "confirmado"},
    )
    cantidades = respuesta.json["pedidos"][0]["cantidades_pedidas"]
    assert (cantidades["total"], cantidades["regulares"],
            cantidades["excepciones"]) == (2, 1, 1)


def test_calendario_respeta_condicion_y_menu(
    app, usuarios_api, bearer_headers, datos_filtros,
):
    """Las fechas marcadas usan los mismos filtros que el listado."""
    filtros = {
        **_rango(0, 0),
        "condicion": "excepcion",
        "tipo_menu_id": str(datos_filtros["tipo_menu_id"]["general"]),
    }
    respuesta = _get(app, usuarios_api, bearer_headers, RUTA_FECHAS, filtros)
    assert respuesta.json["fechas"] == [{
        "fecha": HOY.isoformat(),
        "pendientes": 0, "autorizados": 1, "rechazados": 0,
    }]


def test_listado_respeta_paginacion_configurada(
    app, usuarios_api, bearer_headers, datos_filtros,
):
    """Con un elemento por página, los filtros se aplican al total."""
    from core.configuracion.services import actualizar_configuracion

    actualizar_configuracion(1, False, "")
    respuesta = _get(
        app, usuarios_api, bearer_headers, RUTA_LISTADO,
        {"fecha": HOY.isoformat(), "condicion": "excepcion", "page": "2"},
    )
    assert len(respuesta.json["pedidos"]) == 1
    assert respuesta.json["paginacion"] == {
        "total": 2, "pagina": 2, "por_pagina": 1, "total_paginas": 2,
    }


def test_ordena_por_persona_antes_de_paginar(
    app, usuarios_api, bearer_headers, datos_filtros,
):
    """La referencia de un pedido se elige entre sus solicitudes coincidentes."""
    from core.configuracion.services import actualizar_configuracion

    actualizar_configuracion(1, False, "")
    filtros = {"fecha": HOY.isoformat(), "condicion": "excepcion", "orden": "dni"}
    asc = _get(app, usuarios_api, bearer_headers, RUTA_LISTADO, filtros)
    desc = _get(
        app, usuarios_api, bearer_headers, RUTA_LISTADO, {**filtros, "direccion": "desc"}
    )
    assert asc.json["pedidos"][0]["id"] == datos_filtros["pedidos"][1]
    primero = desc.json["pedidos"][0]
    assert primero["id"] == datos_filtros["pedidos"][0]
    assert primero["persona_referencia"] == {"nombre": "Ana", "apellido": "1", "dni": 30222001}


@pytest.mark.parametrize("ruta", [RUTA_LISTADO, RUTA_FECHAS])
@pytest.mark.parametrize("valor", ["otra", "", "Regular "])
def test_condicion_invalida_responde_400(
    app, usuarios_api, bearer_headers, ruta, valor,
):
    """Solo se aceptan todas, regular o excepcion (sin distinguir mayúsculas)."""
    respuesta = _get(
        app, usuarios_api, bearer_headers, ruta,
        {**_rango(), "condicion": valor},
    )
    if valor == "Regular ":
        assert respuesta.status_code == 200
    else:
        assert respuesta.status_code == 400
        assert "condicion" in respuesta.json["errores"]


def test_resumenes_aceptan_condicion(
    app, usuarios_api, bearer_headers,
):
    """Los resúmenes de Reportes incorporan el filtro de condición."""
    respuesta = _get(
        app, usuarios_api, bearer_headers, "/api/summaries/requests",
        {"condicion": "regular"},
    )
    assert respuesta.status_code == 200


def test_listado_informa_todas_las_comidas_del_pedido(
    app, usuarios_api, bearer_headers, datos_filtros,
):
    """Un pedido por sector y fecha agrupa varias comidas y las lista todas."""
    pedido_id = datos_filtros["pedidos"][0]
    persona_id = db.session.scalar(
        select(Solicitud.personal_id).where(Solicitud.pedido_id == pedido_id)
    )
    db.session.add(Solicitud(
        pedido_id=pedido_id, personal_id=persona_id,
        tipo_comida_id=datos_filtros["tipo_comida_id"]["cena"],
        tipo_menu_id=datos_filtros["tipo_menu_id"]["general"], estado=False,
    ))
    db.session.commit()
    respuesta = _get(
        app, usuarios_api, bearer_headers, RUTA_LISTADO,
        {"fecha": HOY.isoformat(), "estado": "confirmado"},
    )
    pedido = respuesta.json["pedidos"][0]
    cantidades = pedido["cantidades_pedidas"]
    # Los dos almuerzos tienen menús distintos: la comida suma ambos menús.
    assert {c["nombre"]: c["cantidad"] for c in pedido["comidas"]} == {
        "Almuerzo": 2, "Cena": 1,
    }
    assert cantidades["por_comida"] == pedido["comidas"]
    # Cada menú aparece una sola vez, sumando todas sus comidas.
    assert {m["nombre"]: m["cantidad"] for m in cantidades["por_tipo_menu"]} == {
        "General": 2, "Celíaco": 1,
    }
    assert len(cantidades["por_tipo_menu"]) == 2
    assert cantidades["total"] == 3


def test_listado_separa_autorizadas_por_comida(
    app, usuarios_api, bearer_headers, datos_filtros,
):
    """Las autorizadas por comida cuentan decisiones, no cantidades pedidas."""
    pedido_id = datos_filtros["pedidos"][0]
    solicitudes = db.session.scalars(
        select(Solicitud).where(Solicitud.pedido_id == pedido_id)
        .order_by(Solicitud.id)
    ).all()
    for solicitud, decision in zip(solicitudes, (True, False)):
        db.session.add(Autorizacion(
            solicitud_id=solicitud.id, autorizada=decision,
            fecha_autorizacion=datetime.now(),
            user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
        ))
    db.session.commit()
    respuesta = _get(
        app, usuarios_api, bearer_headers, RUTA_LISTADO,
        {"fecha": HOY.isoformat(), "estado": "confirmado"},
    )
    pedido = respuesta.json["pedidos"][0]
    assert pedido["cantidades_pedidas"]["por_comida"][0]["cantidad"] == 2
    autorizadas = pedido["cantidades_autorizadas"]
    assert autorizadas["total"] == 1
    assert autorizadas["por_comida"] == [
        {"id": datos_filtros["tipo_comida_id"]["almuerzo"],
         "nombre": "Almuerzo", "cantidad": 1},
    ]
