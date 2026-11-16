"""Pruebas del retiro multi-comida de la Etapa 2."""

from datetime import date, datetime

from sqlalchemy import func, select

from core.constants import ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION
from core.database import db
from core.models import Autorizacion, Cupo, Entrega, Estado, Pedido, Solicitud, TipoComida
from tests.web.pedidos_fixture import preparar_pedido


def test_registra_varias_comidas_por_persona_y_tercero(
    app, usuarios_api, bearer_headers
):
    """Una entrega atomica agrupa comidas diferentes y un responsable externo."""
    datos = preparar_pedido(app, usuarios_api, cantidad_cupo=5)
    almuerzo = TipoComida(nombre="Almuerzo")
    estado = Estado(nombre="Autorizado")
    db.session.add(almuerzo)
    db.session.add(estado)
    db.session.flush()
    db.session.add(Cupo(sector_id=datos["sector_id"], tipo_comida_id=almuerzo.id, cantidad=5))
    pedido = Pedido(
        fecha_pedido=date.today(),
        sector_id=datos["sector_id"],
        usuario_id=usuarios_api["Jefe de Servicio"],
        estado_id=estado.id,
    )
    db.session.add(pedido)
    db.session.flush()
    solicitudes = []
    for persona_id, comida in (
        (datos["personas"][0], datos["comida_id"]),
        (datos["personas"][0], almuerzo.id),
        (datos["personas"][1], almuerzo.id),
    ):
        solicitud = Solicitud(
            pedido_id=pedido.id,
            personal_id=persona_id,
            tipo_comida_id=comida,
            tipo_menu_id=1,
            estado=False,
        )
        db.session.add(solicitud)
        db.session.flush()
        solicitudes.append(solicitud)
        db.session.add(Autorizacion(
            solicitud_id=solicitud.id,
            autorizada=True,
            user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
            fecha_autorizacion=datetime.now(),
        ))
    db.session.commit()

    respuesta = app.test_client().post(
        "/api/deliveries",
        json={
            "personas": [
                {"personal_id": datos["personas"][0], "comidas": [datos["comida_id"], almuerzo.id]},
                {"personal_id": datos["personas"][1], "comidas": [almuerzo.id]},
            ],
            "responsable": {
                "dni": "30999999",
                "nombre": "Retira",
                "apellido": "Tercero",
            },
        },
        headers=bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR]),
    )

    assert respuesta.status_code == 201, respuesta.json
    assert len(respuesta.json["entrega"]["personas"]) == 2
    assert db.session.scalar(select(func.count(Entrega.id))) == 1
    assert all(solicitud.entrega_id is not None for solicitud in solicitudes)
