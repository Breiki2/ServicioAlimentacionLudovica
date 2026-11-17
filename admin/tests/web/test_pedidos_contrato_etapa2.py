"""Pruebas del contrato agrupado de pedidos de la Etapa 2."""

from datetime import date, timedelta

from sqlalchemy import select

from core.constants import ROL_JEFE_SERVICIO
from core.database import db
from core.models import Cupo, Pedido, Solicitud, TipoComida
from core.models.jefe_sector import jefes_sector
from tests.web.pedidos_fixture import preparar_pedido


def test_crea_un_pedido_por_fecha_y_comidas_por_persona(
    app, usuarios_api, bearer_headers
):
    """Una fecha agrupa varias comidas y cada persona puede elegir distintas."""
    datos = preparar_pedido(app, usuarios_api, cantidad_cupo=5)
    almuerzo = TipoComida(nombre="Almuerzo")
    db.session.add(almuerzo)
    db.session.flush()
    db.session.add(Cupo(sector_id=datos["sector_id"], tipo_comida_id=almuerzo.id, cantidad=5))
    db.session.commit()

    fecha = date.today() + timedelta(days=2)
    respuesta = app.test_client().post(
        "/api/requests",
        json={
            "periodicidad": "diaria",
            "fecha": fecha.isoformat(),
            "personas": [
                {"person_id": datos["personas"][0], "comidas": ["desayuno", "almuerzo"]},
                {"person_id": datos["personas"][1], "comidas": ["almuerzo"]},
            ],
        },
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 201, respuesta.json
    assert len(respuesta.json["pedidos"]) == 1
    pedido_id = respuesta.json["pedidos"][0]["id"]
    pedido = db.session.get(Pedido, pedido_id)
    solicitudes = db.session.scalars(
        select(Solicitud).where(Solicitud.pedido_id == pedido.id)
    ).all()
    assert pedido.fecha_pedido == fecha
    assert len(solicitudes) == 3
    assert {solicitud.tipo_comida.nombre for solicitud in solicitudes} == {
        "Desayuno", "Almuerzo"
    }


def test_carga_periodica_excluye_fechas_sin_registros_parciales(
    app, usuarios_api, bearer_headers
):
    """Las exclusiones se aplican antes de persistir la programacion."""
    datos = preparar_pedido(app, usuarios_api, cantidad_cupo=5)
    inicio = date.today() + timedelta(days=2)
    excluida = inicio + timedelta(days=7)
    respuesta = app.test_client().post(
        "/api/requests",
        json={
            "periodicidad": "semanal",
            "fecha_inicio": inicio.isoformat(),
            "fecha_fin": (inicio + timedelta(days=14)).isoformat(),
            "excluidos": [excluida.isoformat()],
            "personas": [{"person_id": datos["personas"][0], "comidas": ["desayuno"]}],
        },
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 201, respuesta.json
    assert [pedido["fecha"] for pedido in respuesta.json["pedidos"]] == [
        inicio.isoformat(),
        (inicio + timedelta(days=14)).isoformat(),
    ]
