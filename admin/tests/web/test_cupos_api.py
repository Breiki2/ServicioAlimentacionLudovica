"""Pruebas del alta de cupos por la API."""

import pytest

from core.constants import (
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models import Cupo, Sector, TipoComida
from core.models.jefe_sector import jefes_sector


@pytest.fixture
def datos_cupo(app, usuarios_api):
    """Crea sectores (propio, ajeno e inactivo), una comida y asocia al Jefe a
    su sector.
    """
    with app.app_context():
        sector = Sector(nombre="Guardia", descripcion="Guardia", activo=True)
        inactivo = Sector(
            nombre="Cerrado", descripcion="Cerrado", activo=False
        )
        ajeno = Sector(nombre="Laboratorio", descripcion="Laboratorio", activo=True)
        comida = TipoComida(nombre="Desayuno")
        db.session.add_all([sector, ajeno, inactivo, comida])
        db.session.commit()
        db.session.execute(
            jefes_sector.insert().values(
                usuario_id=usuarios_api[ROL_JEFE_SERVICIO], sector_id=sector.id
            )
        )
        db.session.commit()
        return {
            "sector": sector.id,
            "ajeno": ajeno.id,
            "inactivo": inactivo.id,
            "comida": comida.id,
        }


def test_alimentacion_crea_cupo(app, usuarios_api, bearer_headers, datos_cupo):
    """Servicio de Alimentación crea un cupo y recibe 201 con sus datos."""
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
    """Los demás roles operativos reciben 403 al crear un cupo."""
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
    """Datos de alta inválidos responden 400 en JSON."""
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
    """No se puede crear un cupo para un sector inactivo."""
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
    """Un segundo cupo para el mismo sector y comida responde 409."""
    client = app.test_client()
    datos = {
        "sector_id": datos_cupo["sector"],
        "tipo_comida_id": datos_cupo["comida"],
        "cantidad": 1,
    }
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    assert client.post("/api/quotas", json=datos, headers=headers).status_code == 201
    assert client.post("/api/quotas", json=datos, headers=headers).status_code == 409


def _crear_cupo(client, headers, datos_cupo, sector_key="sector"):
    """Crea un cupo de 25 por la API y devuelve su id."""
    respuesta = client.post(
        "/api/quotas",
        json={
            "sector_id": datos_cupo[sector_key],
            "tipo_comida_id": datos_cupo["comida"],
            "cantidad": 25,
        },
        headers=headers,
    )
    assert respuesta.status_code == 201
    return respuesta.json["cupo"]["id"]


def test_alimentacion_modifica_cupo(app, usuarios_api, bearer_headers, datos_cupo):
    """Servicio de Alimentación modifica sector y cantidad de un cupo."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    quota_id = _crear_cupo(client, headers, datos_cupo)

    respuesta = client.put(
        f"/api/quotas/{quota_id}",
        json={
            "sector_id": datos_cupo["ajeno"],
            "tipo_comida_id": datos_cupo["comida"],
            "cantidad": 7,
        },
        headers=headers,
    )

    assert respuesta.status_code == 200
    assert respuesta.json["id"] == quota_id
    assert respuesta.json["sector"]["id"] == datos_cupo["ajeno"]
    assert respuesta.json["cantidad"] == 7


@pytest.mark.parametrize("rol", [ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR])
def test_solo_alimentacion_puede_modificar_cupo(
    app, usuarios_api, bearer_headers, datos_cupo, rol
):
    """Los demás roles operativos reciben 403 al modificar un cupo."""
    client = app.test_client()
    quota_id = _crear_cupo(
        client,
        bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
        datos_cupo,
    )

    respuesta = client.put(
        f"/api/quotas/{quota_id}",
        json={
            "sector_id": datos_cupo["sector"],
            "tipo_comida_id": datos_cupo["comida"],
            "cantidad": 7,
        },
        headers=bearer_headers(usuarios_api[rol]),
    )

    assert respuesta.status_code == 403


@pytest.mark.parametrize(
    "datos",
    [{}, {"sector_id": 1, "tipo_comida_id": 1, "cantidad": 0}],
)
def test_modificar_cupo_valida_entrada(
    app, usuarios_api, bearer_headers, datos_cupo, datos
):
    """Datos de modificación inválidos responden 400 en JSON."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    quota_id = _crear_cupo(client, headers, datos_cupo)
    datos.update(
        sector_id=datos_cupo["sector"], tipo_comida_id=datos_cupo["comida"]
    )

    respuesta = client.put(f"/api/quotas/{quota_id}", json=datos, headers=headers)

    assert respuesta.status_code == 400
    assert respuesta.is_json


def test_modificar_cupo_rechaza_combinacion_existente(
    app, usuarios_api, bearer_headers, datos_cupo
):
    """Mover un cupo a un sector y comida ya ocupados responde 409 y no cambia
    ninguno.
    """
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    original = _crear_cupo(client, headers, datos_cupo)
    destino = _crear_cupo(client, headers, datos_cupo, "ajeno")

    respuesta = client.put(
        f"/api/quotas/{original}",
        json={
            "sector_id": datos_cupo["ajeno"],
            "tipo_comida_id": datos_cupo["comida"],
            "cantidad": 7,
        },
        headers=headers,
    )

    assert respuesta.status_code == 409
    assert client.get(f"/api/quotas/{original}", headers=headers).json["cantidad"] == 25
    assert client.get(f"/api/quotas/{destino}", headers=headers).json["cantidad"] == 25


def test_modificar_cupo_de_sector_inactivo_no_reactiva_sector(
    app, usuarios_api, bearer_headers, datos_cupo
):
    """Se puede editar el cupo de un sector inactivo sin reactivarlo."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    quota_id = _crear_cupo(client, headers, datos_cupo)
    with app.app_context():
        sector = db.session.get(Sector, datos_cupo["sector"])
        sector.activo = False
        db.session.commit()

    respuesta = client.put(
        f"/api/quotas/{quota_id}",
        json={
            "sector_id": datos_cupo["sector"],
            "tipo_comida_id": datos_cupo["comida"],
            "cantidad": 7,
        },
        headers=headers,
    )

    assert respuesta.status_code == 200
    assert respuesta.json["cantidad"] == 7
    assert respuesta.json["sector"]["activo"] is False


@pytest.mark.parametrize("rol", [ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR])
def test_alimentacion_y_comedor_obtienen_detalle(
    app, usuarios_api, bearer_headers, datos_cupo, rol
):
    """Alimentación y Comedor consultan el detalle de cualquier cupo."""
    client = app.test_client()
    quota_id = _crear_cupo(
        client,
        bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
        datos_cupo,
    )

    respuesta = client.get(
        f"/api/quotas/{quota_id}",
        headers=bearer_headers(usuarios_api[rol]),
    )

    assert respuesta.status_code == 200
    assert respuesta.json["id"] == quota_id
    assert respuesta.json["sector"]["id"] == datos_cupo["sector"]
    assert respuesta.json["comida"]["id"] == datos_cupo["comida"]
    assert respuesta.json["cantidad"] == 25


def test_jefe_obtiene_cupo_de_su_sector_y_rechaza_otro(
    app, usuarios_api, bearer_headers, datos_cupo
):
    """El Jefe ve el cupo de su sector y recibe 403 en uno ajeno."""
    client = app.test_client()
    alimentacion = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    propio = _crear_cupo(client, alimentacion, datos_cupo)
    ajeno = _crear_cupo(client, alimentacion, datos_cupo, "ajeno")
    jefe = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])

    assert client.get(f"/api/quotas/{propio}", headers=jefe).status_code == 200
    assert client.get(f"/api/quotas/{ajeno}", headers=jefe).status_code == 403


@pytest.mark.parametrize(
    "rol", [ROL_SERVICIO_ALIMENTACION, ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR]
)
def test_cupo_inexistente_responde_404(app, usuarios_api, bearer_headers, rol):
    """Un cupo inexistente responde 404 en JSON para todos los roles
    operativos.
    """
    respuesta = app.test_client().get(
        "/api/quotas/999999",
        headers=bearer_headers(usuarios_api[rol]),
    )
    assert respuesta.status_code == 404
    assert respuesta.is_json


def test_listado_de_cupos_aplica_filtros_y_paginacion(
    app, usuarios_api, bearer_headers, datos_cupo
):
    """El listado filtra por sector y comida y respeta la paginación."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    _crear_cupo(client, headers, datos_cupo)
    _crear_cupo(client, headers, datos_cupo, "ajeno")

    respuesta = client.get(
        f"/api/quotas?sector_id={datos_cupo['sector']}&tipo_comida_id={datos_cupo['comida']}&page=1",
        headers=headers,
    )

    assert respuesta.status_code == 200
    assert respuesta.json["total"] == 1
    assert len(respuesta.json["cupos"]) == 1
    assert respuesta.json["cupos"][0]["sector"]["id"] == datos_cupo["sector"]


def test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno(
    app, usuarios_api, bearer_headers, datos_cupo
):
    """El Jefe lista solo su sector y recibe 403 al filtrar por otro."""
    client = app.test_client()
    alimentacion = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    _crear_cupo(client, alimentacion, datos_cupo)
    _crear_cupo(client, alimentacion, datos_cupo, "ajeno")
    jefe = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])

    propio = client.get("/api/quotas", headers=jefe)
    ajeno = client.get(
        f"/api/quotas?sector_id={datos_cupo['ajeno']}", headers=jefe
    )

    assert propio.status_code == 200
    assert propio.json["total"] == 1
    assert propio.json["cupos"][0]["sector"]["id"] == datos_cupo["sector"]
    assert ajeno.status_code == 403


@pytest.mark.parametrize("filtro", ["sector_id=no", "tipo_comida_id=0", "page=0"])
def test_listado_de_cupos_rechaza_filtros_invalidos(
    app, usuarios_api, bearer_headers, datos_cupo, filtro
):
    """Filtros inválidos del listado responden 400 en JSON."""
    respuesta = app.test_client().get(
        f"/api/quotas?{filtro}",
        headers=bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR]),
    )
    assert respuesta.status_code == 400
    assert respuesta.is_json
