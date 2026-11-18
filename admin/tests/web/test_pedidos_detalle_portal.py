"""Pruebas del detalle, la edición y el borrado por día de pedidos (HU-18/19)."""

from datetime import date, timedelta

from sqlalchemy import select

from core.constants import ROL_JEFE_SERVICIO
from core.database import db
from core.models import Estado, Pedido, Solicitud
from tests.web.pedidos_fixture import preparar_pedido


def _crear_serie(app, usuarios_api, bearer_headers, dias=3):
    """Crea una programación diaria de varios días y devuelve sus pedidos."""
    datos = preparar_pedido(app, usuarios_api, cantidad_cupo=5)
    inicio = date.today() + timedelta(days=2)
    respuesta = app.test_client().post(
        "/api/requests",
        json={
            "periodicidad": "diaria",
            "fecha_inicio": inicio.isoformat(),
            "fecha_fin": (inicio + timedelta(days=dias - 1)).isoformat(),
            "personas": [
                {"person_id": datos["personas"][0], "comidas": ["desayuno"]},
            ],
        },
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == 201, respuesta.json
    datos["pedidos"] = [pedido["id"] for pedido in respuesta.json["pedidos"]]
    return datos


def _crear_simple(app, usuarios_api, bearer_headers):
    """Crea un pedido diario de un día con una persona."""
    datos = preparar_pedido(app, usuarios_api, cantidad_cupo=1)
    respuesta = app.test_client().post(
        "/api/requests",
        json={
            "periodicidad": "diaria",
            "fecha": (date.today() + timedelta(days=2)).isoformat(),
            "personas": [
                {"person_id": datos["personas"][0], "comidas": ["desayuno"]},
            ],
        },
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == 201, respuesta.json
    datos["pedido_id"] = respuesta.json["pedidos"][0]["id"]
    return datos


def _detalle(app, usuarios_api, bearer_headers, pedido_id):
    return app.test_client().get(
        f"/api/requests/{pedido_id}",
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )


def _put(app, usuarios_api, bearer_headers, pedido_id, cuerpo):
    return app.test_client().put(
        f"/api/requests/{pedido_id}",
        json=cuerpo,
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )


def _delete(app, usuarios_api, bearer_headers, pedido_id, query=""):
    return app.test_client().delete(
        f"/api/requests/{pedido_id}{query}",
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )


def _pedidos_activos(programacion_id):
    return db.session.scalars(
        select(Pedido.id).where(
            Pedido.programacion_id == programacion_id,
            Pedido.fecha_eliminacion.is_(None),
        )
    ).all()


def test_detalle_informa_version_modificable_y_dias_de_la_serie(
    app, usuarios_api, bearer_headers
):
    """El detalle expone lo que el portal necesita para editar por día."""
    datos = _crear_serie(app, usuarios_api, bearer_headers)
    respuesta = _detalle(app, usuarios_api, bearer_headers, datos["pedidos"][0])

    assert respuesta.status_code == 200
    assert respuesta.json["modificable"] is True
    assert respuesta.json["fecha_modificacion"]
    dias = respuesta.json["programacion"]["dias"]
    assert [dia["id"] for dia in dias] == datos["pedidos"]


def test_totales_de_la_serie_suman_los_dias_reales_tras_editar_uno(
    app, usuarios_api, bearer_headers
):
    """Editar un día no multiplica: la serie suma lo que tiene cada día."""
    datos = _crear_serie(app, usuarios_api, bearer_headers, dias=2)
    respuesta = _put(app, usuarios_api, bearer_headers, datos["pedidos"][1], {
        "personas": [
            {"person_id": persona_id, "comidas": ["desayuno"]}
            for persona_id in datos["personas"]
        ],
    })
    assert respuesta.status_code == 200, respuesta.json

    for pedido_id in datos["pedidos"]:
        detalle = _detalle(app, usuarios_api, bearer_headers, pedido_id).json
        assert detalle["cantidades_pedidas"]["total"] == 3
        assert detalle["cantidades_pedidas"]["por_comida"][0]["cantidad"] == 3
    primero = _detalle(app, usuarios_api, bearer_headers, datos["pedidos"][0])
    assert len(primero.json["personas"]) == 1


def test_detalle_no_modificable_si_esta_autorizado_o_vencido(
    app, usuarios_api, bearer_headers
):
    """Autorizado o con corte vencido, el detalle no ofrece editar."""
    datos = _crear_serie(app, usuarios_api, bearer_headers, dias=2)
    autorizado = Estado(nombre="Autorizado")
    db.session.add(autorizado)
    db.session.flush()
    primero = db.session.get(Pedido, datos["pedidos"][0])
    primero.estado_id = autorizado.id
    segundo = db.session.get(Pedido, datos["pedidos"][1])
    segundo.fecha_pedido = date.today() - timedelta(days=1)
    db.session.commit()

    for pedido_id in datos["pedidos"]:
        respuesta = _detalle(app, usuarios_api, bearer_headers, pedido_id)
        assert respuesta.status_code == 200
        assert respuesta.json["modificable"] is False


def test_put_con_version_vigente_actualiza_y_devuelve_clasificacion(
    app, usuarios_api, bearer_headers
):
    """Con la versión leída, el PUT guarda y devuelve la condición."""
    datos = _crear_simple(app, usuarios_api, bearer_headers)
    version = _detalle(
        app, usuarios_api, bearer_headers, datos["pedido_id"]
    ).json["fecha_modificacion"]

    respuesta = _put(app, usuarios_api, bearer_headers, datos["pedido_id"], {
        "fecha_modificacion": version,
        "personas": [
            {"person_id": persona_id, "comidas": ["desayuno"]}
            for persona_id in datos["personas"]
        ],
    })

    assert respuesta.status_code == 200, respuesta.json
    clasificaciones = sorted(
        item["clasificacion"] for item in respuesta.json["personas"]
    )
    assert clasificaciones == ["excepcion", "regular"]


def test_put_con_version_vieja_responde_409_sin_cambios(
    app, usuarios_api, bearer_headers
):
    """Si el pedido cambió durante la edición, no se pisa."""
    datos = _crear_simple(app, usuarios_api, bearer_headers)
    respuesta = _put(app, usuarios_api, bearer_headers, datos["pedido_id"], {
        "fecha_modificacion": "2000-01-01T00:00:00+00:00",
        "personas": [{"person_id": datos["personas"][1], "comidas": ["desayuno"]}],
    })

    assert respuesta.status_code == 409
    assert "fecha_modificacion" in respuesta.json["errores"]
    personas = db.session.scalars(
        select(Solicitud.personal_id).where(
            Solicitud.pedido_id == datos["pedido_id"],
            Solicitud.fecha_eliminacion.is_(None),
        )
    ).all()
    assert personas == [datos["personas"][0]]


def test_put_con_version_invalida_responde_400(
    app, usuarios_api, bearer_headers
):
    """Una versión con formato inválido es un error de datos."""
    datos = _crear_simple(app, usuarios_api, bearer_headers)
    respuesta = _put(app, usuarios_api, bearer_headers, datos["pedido_id"], {
        "fecha_modificacion": "ayer",
        "personas": [{"person_id": datos["personas"][0], "comidas": ["desayuno"]}],
    })

    assert respuesta.status_code == 400
    assert "fecha_modificacion" in respuesta.json["errores"]


def test_delete_por_dia_retira_solo_ese_pedido(
    app, usuarios_api, bearer_headers
):
    """Con alcance=dia, el resto de la serie se conserva."""
    datos = _crear_serie(app, usuarios_api, bearer_headers)
    programacion_id = db.session.get(Pedido, datos["pedidos"][0]).programacion_id

    respuesta = _delete(
        app, usuarios_api, bearer_headers, datos["pedidos"][1], "?alcance=dia"
    )

    assert respuesta.status_code == 200, respuesta.json
    assert sorted(_pedidos_activos(programacion_id)) == sorted(
        [datos["pedidos"][0], datos["pedidos"][2]]
    )


def test_delete_por_dia_funciona_aunque_otro_dia_este_vencido(
    app, usuarios_api, bearer_headers
):
    """Un día vencido de la serie no bloquea retirar otro día vigente."""
    datos = _crear_serie(app, usuarios_api, bearer_headers, dias=2)
    vencido = db.session.get(Pedido, datos["pedidos"][0])
    vencido.fecha_pedido = date.today() - timedelta(days=1)
    db.session.commit()

    serie = _delete(app, usuarios_api, bearer_headers, datos["pedidos"][1])
    dia = _delete(
        app, usuarios_api, bearer_headers, datos["pedidos"][1], "?alcance=dia"
    )

    assert serie.status_code == 409
    assert dia.status_code == 200, dia.json


def test_delete_sin_alcance_sigue_retirando_la_serie(
    app, usuarios_api, bearer_headers
):
    """El comportamiento por defecto del borrado no cambia."""
    datos = _crear_serie(app, usuarios_api, bearer_headers)
    programacion_id = db.session.get(Pedido, datos["pedidos"][0]).programacion_id

    respuesta = _delete(app, usuarios_api, bearer_headers, datos["pedidos"][0])

    assert respuesta.status_code == 200, respuesta.json
    assert _pedidos_activos(programacion_id) == []


def test_delete_por_dia_rechaza_pedido_no_confirmado(
    app, usuarios_api, bearer_headers
):
    """Un día autorizado no se puede retirar."""
    datos = _crear_serie(app, usuarios_api, bearer_headers, dias=2)
    autorizado = Estado(nombre="Autorizado")
    db.session.add(autorizado)
    db.session.flush()
    db.session.get(Pedido, datos["pedidos"][0]).estado_id = autorizado.id
    db.session.commit()

    respuesta = _delete(
        app, usuarios_api, bearer_headers, datos["pedidos"][0], "?alcance=dia"
    )

    assert respuesta.status_code == 409


def test_delete_con_alcance_invalido_responde_400(
    app, usuarios_api, bearer_headers
):
    """Solo se acepta alcance=dia."""
    datos = _crear_simple(app, usuarios_api, bearer_headers)
    respuesta = _delete(
        app, usuarios_api, bearer_headers, datos["pedido_id"], "?alcance=todo"
    )

    assert respuesta.status_code == 400
    assert "alcance" in respuesta.json["errores"]
