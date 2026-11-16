"""Pruebas del detalle, la autorización, el rechazo y la corrección."""

from datetime import date, datetime, timedelta

import pytest

from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models import (
    Autorizacion, Entrega, Estado, Pedido, Personal, Sector, Solicitud,
    TipoComida, TipoMenu, TipoPersonal,
)

HOY = date.today()


@pytest.fixture
def crear_pedido(app, usuarios_api):
    """Devuelve una fábrica de pedidos con dos personas y dos comidas.

    Ana pide Almuerzo (Regular) y Cena (Excepción); Luis pide Almuerzo
    (Excepción). Cada llamada usa un sector propio, porque solo puede haber
    un pedido por sector y fecha.
    """
    comidas = {n: TipoComida(nombre=n) for n in ("Almuerzo", "Cena")}
    menus = {n: TipoMenu(nombre=n) for n in ("General", "Celíaco")}
    tipo = TipoPersonal(nombre="Personal Fijo")
    estados = {n: Estado(nombre=n) for n in (
        "Confirmado", "Autorizado", "Rechazado"
    )}
    db.session.add_all([
        *comidas.values(), *menus.values(), tipo, *estados.values(),
    ])
    db.session.flush()
    creados = []

    def fabricar(dias=0, estado="Confirmado"):
        sector = Sector(
            nombre=f"Sector {len(creados)}", descripcion="Prueba"
        )
        db.session.add(sector)
        db.session.flush()
        personas = [
            Personal(
                dni=30500000 + len(creados) * 10 + i, nombre=nombre,
                apellido="Prueba", tipo_personal=tipo, tipo_menu=menu,
                sector=sector,
            )
            for i, (nombre, menu) in enumerate(
                (("Ana", menus["General"]), ("Luis", menus["Celíaco"]))
            )
        ]
        db.session.add_all(personas)
        db.session.flush()
        pedido = Pedido(
            fecha_pedido=HOY + timedelta(days=dias), sector_id=sector.id,
            estado_id=estados[estado].id,
            usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
        )
        db.session.add(pedido)
        db.session.flush()
        especificaciones = [
            (personas[0], comidas["Almuerzo"], False),
            (personas[0], comidas["Cena"], True),
            (personas[1], comidas["Almuerzo"], True),
        ]
        solicitudes = []
        for persona, comida, excepcion in especificaciones:
            solicitud = Solicitud(
                pedido_id=pedido.id, personal_id=persona.id,
                tipo_comida_id=comida.id, tipo_menu_id=persona.tipo_menu_id,
                estado=excepcion,
            )
            db.session.add(solicitud)
            solicitudes.append(solicitud)
        db.session.commit()
        creados.append(pedido)
        return {
            "pedido": pedido, "solicitudes": solicitudes,
            "personas": personas,
        }

    return fabricar


def _autorizar(usuarios_api, solicitudes, decisiones):
    """Registra decisiones previas sin pasar por la API."""
    for solicitud, decision in zip(solicitudes, decisiones):
        db.session.add(Autorizacion(
            solicitud_id=solicitud.id, autorizada=decision,
            fecha_autorizacion=datetime.now(),
            user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
        ))
    db.session.commit()


def _entregar(usuarios_api, solicitud, persona):
    """Marca una solicitud como entregada."""
    entrega = Entrega(
        personal_id=persona.id, responsable_dni=str(persona.dni),
        responsable_nombre=persona.nombre,
        responsable_apellido=persona.apellido,
        usuario_id=usuarios_api[ROL_SECTOR_COMEDOR],
    )
    db.session.add(entrega)
    db.session.flush()
    solicitud.entrega_id = entrega.id
    db.session.commit()


def _detalle(app, usuarios_api, bearer_headers, pedido_id,
             rol=ROL_SERVICIO_ALIMENTACION):
    """Consulta el detalle de autorización de un pedido."""
    return app.test_client().get(
        f"/api/authorizations/{pedido_id}",
        headers=bearer_headers(usuarios_api[rol]),
    )


def test_detalle_muestra_solicitudes_y_cantidades_separadas(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Persona, comida, menú y condición; pedidas y autorizadas aparte."""
    datos = crear_pedido()
    _autorizar(usuarios_api, datos["solicitudes"][:2], (True, False))
    respuesta = _detalle(
        app, usuarios_api, bearer_headers, datos["pedido"].id
    )
    assert respuesta.status_code == 200
    pedido = respuesta.json["pedido"]
    filas = {
        (s["persona"]["nombre"], s["tipo_comida"]["nombre"]): (
            s["tipo_menu"]["nombre"], s["condicion"],
            s["autorizacion"] and s["autorizacion"]["autorizada"],
        )
        for s in pedido["solicitudes"]
    }
    assert filas == {
        ("Ana", "Almuerzo"): ("General", "regular", True),
        ("Ana", "Cena"): ("General", "excepcion", False),
        ("Luis", "Almuerzo"): ("Celíaco", "excepcion", None),
    }
    pedidas = pedido["cantidades_pedidas"]
    autorizadas = pedido["cantidades_autorizadas"]
    assert pedidas["total"] == 3
    assert {c["nombre"]: c["cantidad"] for c in pedidas["por_comida"]} == {
        "Almuerzo": 2, "Cena": 1,
    }
    assert (autorizadas["total"], autorizadas["no_autorizadas"],
            autorizadas["pendientes"]) == (1, 1, 1)
    assert {c["nombre"]: c["cantidad"] for c in autorizadas["por_comida"]} == {
        "Almuerzo": 1, "Cena": 0,
    }


def test_detalle_informa_version_y_estado_de_edicion(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Incluye la fecha de modificación, solo lectura y entregas."""
    hoy = crear_pedido()
    ayer = crear_pedido(dias=-1)
    _entregar(usuarios_api, hoy["solicitudes"][0], hoy["personas"][0])

    pedido = _detalle(
        app, usuarios_api, bearer_headers, hoy["pedido"].id
    ).json["pedido"]
    assert pedido["fecha_modificacion"]
    assert pedido["solo_lectura"] is False
    assert pedido["tiene_entregas"] is True
    assert [s["entregada"] for s in pedido["solicitudes"]] == [
        True, False, False,
    ]

    pedido = _detalle(
        app, usuarios_api, bearer_headers, ayer["pedido"].id
    ).json["pedido"]
    assert pedido["solo_lectura"] is True
    assert pedido["tiene_entregas"] is False


def test_detalle_de_pedido_inexistente_responde_404(
    app, usuarios_api, bearer_headers,
):
    """Un pedido que no existe no expone datos."""
    respuesta = _detalle(app, usuarios_api, bearer_headers, 999)
    assert respuesta.status_code == 404


@pytest.mark.parametrize(
    "rol", [ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_ADMINISTRADOR]
)
def test_detalle_solo_para_servicio_de_alimentacion(
    app, usuarios_api, bearer_headers, crear_pedido, rol,
):
    """Los demás roles reciben 403."""
    datos = crear_pedido()
    respuesta = _detalle(
        app, usuarios_api, bearer_headers, datos["pedido"].id, rol=rol
    )
    assert respuesta.status_code == 403
