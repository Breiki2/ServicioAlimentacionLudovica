"""Pruebas de filtros de /api/authorized-meals."""

from datetime import date, datetime

from core.constants import ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION
from core.database import db
from core.models import Autorizacion, Entrega, Estado, Pedido, Solicitud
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
