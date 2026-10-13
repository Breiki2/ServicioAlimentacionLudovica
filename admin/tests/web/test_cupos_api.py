"""Pruebas del alta de cupos por la API."""

import pytest

from core.constants import (
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models import Cupo, Sector, TipoComida


@pytest.fixture
def datos_cupo(app):
    with app.app_context():
        sector = Sector(nombre="Guardia", descripcion="Guardia", activo=True)
        inactivo = Sector(
            nombre="Cerrado", descripcion="Cerrado", activo=False
        )
        comida = TipoComida(nombre="Desayuno")
        db.session.add_all([sector, inactivo, comida])
        db.session.commit()
        return {"sector": sector.id, "inactivo": inactivo.id, "comida": comida.id}


def test_alimentacion_crea_cupo(app, usuarios_api, bearer_headers, datos_cupo):
    respuesta = app.test_client().post(
        "/api/quotas",
        json={
            "sector_id": datos_cupo["sector"],
            "tipo_comida_id": datos_cupo["comida"],
            "cantidad": 25,
        },
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )

    assert respuesta.status_code == 201
    assert respuesta.json["cupo"]["cantidad"] == 25
    assert respuesta.json["cupo"]["sector"]["id"] == datos_cupo["sector"]
    assert respuesta.json["cupo"]["comida"]["id"] == datos_cupo["comida"]


@pytest.mark.parametrize("rol", [ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR])
def test_solo_alimentacion_puede_crear_cupo(
    app, usuarios_api, bearer_headers, datos_cupo, rol
):
    respuesta = app.test_client().post(
        "/api/quotas",
        json={"sector_id": datos_cupo["sector"], "tipo_comida_id": datos_cupo["comida"], "cantidad": 1},
        headers=bearer_headers(usuarios_api[rol]),
    )
    assert respuesta.status_code == 403


@pytest.mark.parametrize(
    "datos",
    [
        {},
        {"sector_id": 1, "tipo_comida_id": 1, "cantidad": 0},
        {"sector_id": -1, "tipo_comida_id": 1, "cantidad": 1},
    ],
)
def test_datos_invalidos_responden_400(
    app, usuarios_api, bearer_headers, datos_cupo, datos
):
    if datos.get("sector_id") == 1:
        datos["sector_id"] = datos_cupo["sector"]
        datos["tipo_comida_id"] = datos_cupo["comida"]
    respuesta = app.test_client().post(
        "/api/quotas",
        json=datos,
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 400
    assert respuesta.is_json


def test_sector_inactivo_responde_400(
    app, usuarios_api, bearer_headers, datos_cupo
):
    respuesta = app.test_client().post(
        "/api/quotas",
        json={
            "sector_id": datos_cupo["inactivo"],
            "tipo_comida_id": datos_cupo["comida"],
            "cantidad": 1,
        },
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 400


def test_no_hay_dos_cupos_vigentes_para_sector_y_comida(
    app, usuarios_api, bearer_headers, datos_cupo
):
    client = app.test_client()
    datos = {
        "sector_id": datos_cupo["sector"],
        "tipo_comida_id": datos_cupo["comida"],
        "cantidad": 1,
    }
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    assert client.post("/api/quotas", json=datos, headers=headers).status_code == 201
    assert client.post("/api/quotas", json=datos, headers=headers).status_code == 409
