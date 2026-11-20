"""Pruebas de filtros de /api/authorized-meals."""

from datetime import date, datetime

from core.constants import ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION
from core.database import db
from core.models import (
    Autorizacion,
    Entrega,
    Estado,
    Pedido,
    Personal,
    Sector,
    Solicitud,
)
from tests.web.pedidos_fixture import preparar_pedido


def test_authorized_meals_filtra_solo_pendientes(
    app, usuarios_api, bearer_headers
):
    """El parámetro solo_pendientes separa solicitudes pendientes y entregadas."""
    datos = preparar_pedido(app, usuarios_api, cantidad_cupo=5)
    estado = Estado(nombre="Autorizado")
    db.session.add(estado)
    db.session.flush()
    pedido = Pedido(
        fecha_pedido=date.today(),
        sector_id=datos["sector_id"],
        usuario_id=usuarios_api["Jefe de Servicio"],
        estado_id=estado.id,
    )
    db.session.add(pedido)
    db.session.flush()
    entrega = Entrega(
        personal_id=datos["personas"][0],
        responsable_dni="30000101",
        responsable_nombre="Ana",
        responsable_apellido="Fija",
        usuario_id=usuarios_api[ROL_SECTOR_COMEDOR],
    )
    db.session.add(entrega)
    db.session.flush()
    sol_entregada = Solicitud(
        pedido_id=pedido.id,
        personal_id=datos["personas"][0],
        tipo_comida_id=datos["comida_id"],
        tipo_menu_id=1,
        estado=False,
        entrega_id=entrega.id,
    )
    sol_pendiente = Solicitud(
        pedido_id=pedido.id,
        personal_id=datos["personas"][1],
        tipo_comida_id=datos["comida_id"],
        tipo_menu_id=1,
        estado=False,
        entrega_id=None,
    )
    db.session.add_all([sol_entregada, sol_pendiente])
    db.session.flush()
    for sol in (sol_entregada, sol_pendiente):
        db.session.add(
            Autorizacion(
                solicitud_id=sol.id,
                autorizada=True,
                user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
                fecha_autorizacion=datetime.now(),
            )
        )
    db.session.commit()

    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR])
    hoy = date.today().isoformat()

    resp_pend = client.get(
        "/api/authorized-meals",
        query_string={
            "fecha": hoy,
            "tipo_comida_id": datos["comida_id"],
            "solo_pendientes": "true",
        },
        headers=headers,
    )
    assert resp_pend.status_code == 200
    assert [c["solicitud_id"] for c in resp_pend.json["comidas"]] == [
        sol_pendiente.id
    ]
    assert resp_pend.json["totales"]["pendientes"] == 1

    resp_ent = client.get(
        "/api/authorized-meals",
        query_string={
            "fecha": hoy,
            "tipo_comida_id": datos["comida_id"],
            "solo_pendientes": "false",
        },
        headers=headers,
    )
    assert resp_ent.status_code == 200
    assert [c["solicitud_id"] for c in resp_ent.json["comidas"]] == [
        sol_entregada.id
    ]

    resp_bad = client.get(
        "/api/authorized-meals",
        query_string={"fecha": hoy, "solo_pendientes": "quizas"},
        headers=headers,
    )
    assert resp_bad.status_code == 400
    assert "solo_pendientes" in resp_bad.json["errores"]


def test_kiosk_meals_filtra_estados_modulares(
    app, usuarios_api, bearer_headers
):
    """GET /api/kiosk-meals devuelve y combina pendiente, entregada y no_autorizada."""
    datos = preparar_pedido(app, usuarios_api, cantidad_cupo=5)
    est_aut = Estado(nombre="Autorizado")
    est_conf = Estado(nombre="Confirmado")
    otro_sector = Sector(
        nombre="Sector Confirmado", descripcion="Test", activo=True
    )
    tercera_persona = Personal(
        dni=30000103,
        nombre="Carlos",
        apellido="Excepcion",
        estado=True,
        tipo_personal_id=1,
        tipo_menu_id=1,
        sector_id=datos["sector_id"],
    )
    db.session.add_all([est_aut, est_conf, otro_sector, tercera_persona])
    db.session.flush()

    pedido_aut = Pedido(
        fecha_pedido=date.today(),
        sector_id=datos["sector_id"],
        usuario_id=usuarios_api["Jefe de Servicio"],
        estado_id=est_aut.id,
    )
    pedido_conf = Pedido(
        fecha_pedido=date.today(),
        sector_id=otro_sector.id,
        usuario_id=usuarios_api["Jefe de Servicio"],
        estado_id=est_conf.id,
    )
    db.session.add_all([pedido_aut, pedido_conf])
    db.session.flush()

    entrega = Entrega(
        personal_id=datos["personas"][0],
        responsable_dni="30000101",
        responsable_nombre="Ana",
        responsable_apellido="Fija",
        usuario_id=usuarios_api[ROL_SECTOR_COMEDOR],
    )
    db.session.add(entrega)
    db.session.flush()

    sol_entregada = Solicitud(
        pedido_id=pedido_aut.id,
        personal_id=datos["personas"][0],
        tipo_comida_id=datos["comida_id"],
        tipo_menu_id=1,
        estado=False,
        entrega_id=entrega.id,
    )
    sol_pendiente = Solicitud(
        pedido_id=pedido_aut.id,
        personal_id=datos["personas"][1],
        tipo_comida_id=datos["comida_id"],
        tipo_menu_id=1,
        estado=False,
    )
    sol_no_aut_decision = Solicitud(
        pedido_id=pedido_aut.id,
        personal_id=tercera_persona.id,
        tipo_comida_id=datos["comida_id"],
        tipo_menu_id=1,
        estado=True,
    )
    sol_confirmada = Solicitud(
        pedido_id=pedido_conf.id,
        personal_id=datos["personas"][0],
        tipo_comida_id=datos["comida_id"],
        tipo_menu_id=1,
        estado=False,
    )
    db.session.add_all(
        [sol_entregada, sol_pendiente, sol_no_aut_decision, sol_confirmada]
    )
    db.session.flush()
    for sol, aut in (
        (sol_entregada, True),
        (sol_pendiente, True),
        (sol_no_aut_decision, False),
    ):
        db.session.add(
            Autorizacion(
                solicitud_id=sol.id,
                autorizada=aut,
                user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
                fecha_autorizacion=datetime.now(),
            )
        )
    db.session.commit()

    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR])
    hoy = date.today().isoformat()

    # Solo pendientes
    r_pend = client.get(
        "/api/kiosk-meals",
        query_string={
            "fecha": hoy,
            "tipo_comida_id": datos["comida_id"],
            "estados": "pendiente",
        },
        headers=headers,
    )
    assert r_pend.status_code == 200
    assert [c["solicitud_id"] for c in r_pend.json["comidas"]] == [
        sol_pendiente.id
    ]
    assert r_pend.json["comidas"][0]["autorizada"] is True
    assert r_pend.json["comidas"][0]["entregada"] is False
    assert r_pend.json["totales"] == {
        "autorizadas": 1,
        "entregadas": 0,
        "pendientes": 1,
        "no_autorizadas": 0,
    }

    # Pendientes + No autorizadas (excluye entregada)
    r_no_aut = client.get(
        "/api/kiosk-meals",
        query_string={
            "fecha": hoy,
            "tipo_comida_id": datos["comida_id"],
            "estados": "pendiente,no_autorizada",
        },
        headers=headers,
    )
    assert r_no_aut.status_code == 200
    ids_no_aut = {c["solicitud_id"] for c in r_no_aut.json["comidas"]}
    assert ids_no_aut == {
        sol_pendiente.id,
        sol_no_aut_decision.id,
        sol_confirmada.id,
    }
    assert r_no_aut.json["totales"]["no_autorizadas"] == 2
    assert r_no_aut.json["totales"]["pendientes"] == 1
    assert r_no_aut.json["totales"]["entregadas"] == 0

    # Todas (sin parámetro estados)
    r_all = client.get(
        "/api/kiosk-meals",
        query_string={"fecha": hoy, "tipo_comida_id": datos["comida_id"]},
        headers=headers,
    )
    assert r_all.status_code == 200
    assert r_all.json["paginacion"]["total"] == 4
    assert r_all.json["totales"] == {
        "autorizadas": 2,
        "entregadas": 1,
        "pendientes": 1,
        "no_autorizadas": 2,
    }

    # Validación 400 y seguridad 401/403
    r_bad = client.get(
        "/api/kiosk-meals",
        query_string={"fecha": hoy, "estados": "invalido"},
        headers=headers,
    )
    assert r_bad.status_code == 400
    assert "estados" in r_bad.json["errores"]

    assert client.get("/api/kiosk-meals", query_string={"fecha": hoy}).status_code == 401
    r_403 = client.get(
        "/api/kiosk-meals",
        query_string={"fecha": hoy},
        headers=bearer_headers(usuarios_api["Jefe de Servicio"]),
    )
    assert r_403.status_code == 403
