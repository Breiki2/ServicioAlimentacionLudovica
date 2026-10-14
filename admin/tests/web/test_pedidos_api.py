"""Pruebas del endpoint de creación de pedidos periódicos."""

from datetime import date, timedelta

import pytest
from sqlalchemy import select

from core.constants import ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION
from core.database import db
from core.models import (
    Autorizacion,
    Cupo,
    Estado,
    Entrega,
    Personal,
    ProgramacionPedido,
    Sector,
    Solicitud,
    TipoComida,
    TipoMenu,
    TipoPersonal,
    User,
    jefes_sector,
)
from core.pedidos.services import generar_fechas


def _preparar_pedido(app, usuarios_api, cantidad_cupo=1):
    """Crea los catálogos y las personas necesarias para la API."""
    sector = Sector(nombre="Pediatría", descripcion="Sector propio", activo=True)
    comida = TipoComida(nombre="Desayuno")
    menu = TipoMenu(nombre="General")
    fijo = TipoPersonal(nombre="Personal Fijo")
    residente = TipoPersonal(nombre="Residente")
    estado = Estado(nombre="Confirmado")
    db.session.add_all([sector, comida, menu, fijo, residente, estado])
    db.session.flush()

    db.session.execute(
        jefes_sector.insert().values(
            usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
            sector_id=sector.id,
        )
    )
    personas = [
        Personal(
            dni=30000101,
            nombre="Ana",
            apellido="Fija",
            estado=True,
            tipo_personal=fijo,
            tipo_menu=menu,
            sector=sector,
        ),
        Personal(
            dni=30000102,
            nombre="Luis",
            apellido="Residente",
            estado=True,
            tipo_personal=residente,
            tipo_menu=menu,
            sector=None,
        ),
    ]
    cupo = Cupo(
        cantidad=cantidad_cupo,
        sector_id=sector.id,
        tipo_comida_id=comida.id,
    )
    db.session.add_all([*personas, cupo])
    db.session.commit()
    return {
        "sector_id": sector.id,
        "comida_id": comida.id,
        "personas": [persona.id for persona in personas],
    }


def _payload(personas, *, comidas=None, **fechas):
    """Construye una programación diaria con lista de personas compartida."""
    return {
        "periodicidad": "diaria",
        **fechas,
        "personas": personas,
        "comidas": comidas or ["desayuno"],
    }


def test_endpoint_guarda_estado_regular_y_excepcion_segun_el_cupo(
    app, usuarios_api, bearer_headers
):
    """False representa Regular y True representa Excepción en Solicitud.estado."""
    datos = _preparar_pedido(app, usuarios_api, cantidad_cupo=1)
    client = app.test_client()

    respuesta = client.post(
        "/api/requests",
        json=_payload(datos["personas"], fecha="2026-10-12"),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 201
    assert respuesta.json["programacion"]["sector_id"] == datos["sector_id"]
    assert len(respuesta.json["pedidos"]) == 1
    assert [
        solicitud["clasificacion"]
        for solicitud in respuesta.json["pedidos"][0]["solicitudes"]
    ] == ["regular", "excepcion"]

    estados = db.session.scalars(
        select(Solicitud.estado).order_by(Solicitud.id)
    ).all()
    assert estados == [False, True]
    assert db.session.query(ProgramacionPedido).count() == 1


def test_modificar_cupo_no_recalcula_solicitudes_existentes(
    app, usuarios_api, bearer_headers
):
    """La clasificación persistida no cambia al editar el cupo."""
    datos = _preparar_pedido(app, usuarios_api, cantidad_cupo=1)
    client = app.test_client()
    respuesta_pedido = client.post(
        "/api/requests",
        json=_payload(datos["personas"], fecha="2026-10-12"),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta_pedido.status_code == 201

    cupo_id = db.session.scalar(
        select(Cupo.id).where(Cupo.sector_id == datos["sector_id"])
    )
    respuesta_cupo = client.put(
        f"/api/quotas/{cupo_id}",
        json={
            "sector_id": datos["sector_id"],
            "tipo_comida_id": datos["comida_id"],
            "cantidad": 5,
        },
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )

    assert respuesta_cupo.status_code == 200
    assert db.session.scalars(select(Solicitud.estado).order_by(Solicitud.id)).all() == [
        False,
        True,
    ]


def _crear_pedido_con_compromisos(
    app, usuarios_api, bearer_headers, entregas, fecha=None, mixto=False
):
    """Crea dos autorizaciones o dos entregas para la misma fecha."""
    datos = _preparar_pedido(app, usuarios_api, cantidad_cupo=1)
    client = app.test_client()
    respuesta = client.post(
        "/api/requests",
        json=_payload(datos["personas"], fecha=(fecha or date.today()).isoformat()),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == 201
    solicitudes = db.session.scalars(
        select(Solicitud).order_by(Solicitud.id)
    ).all()
    if entregas:
        for solicitud in solicitudes:
            solicitud.entrega = Entrega(
                personal_id=solicitud.personal_id,
                usuario_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
            )
    elif mixto:
        solicitudes[1].entrega = Entrega(
            personal_id=solicitudes[1].personal_id,
            usuario_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
        )
        db.session.add(
            Autorizacion(
                autorizada=True,
                solicitud_id=solicitudes[0].id,
                user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
            )
        )
    else:
        db.session.add_all(
            [
                Autorizacion(
                    autorizada=True,
                    solicitud_id=solicitud.id,
                    user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
                )
                for solicitud in solicitudes
            ]
        )
    db.session.commit()
    return datos


@pytest.mark.parametrize("entregas", [False, True])
def test_no_reduce_cupo_por_autorizaciones_o_entregas(
    app, usuarios_api, bearer_headers, entregas
):
    """Rechaza una cantidad menor al máximo comprometido por fecha."""
    datos = _crear_pedido_con_compromisos(
        app, usuarios_api, bearer_headers, entregas
    )
    client = app.test_client()
    cupo_id = db.session.scalar(
        select(Cupo.id).where(Cupo.sector_id == datos["sector_id"])
    )

    respuesta = client.put(
        f"/api/quotas/{cupo_id}",
        json={
            "sector_id": datos["sector_id"],
            "tipo_comida_id": datos["comida_id"],
            "cantidad": 1,
        },
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )

    assert respuesta.status_code == 400
    assert respuesta.is_json


def test_cuenta_una_vez_autorizaciones_y_entregas_distintas(
    app, usuarios_api, bearer_headers
):
    """La unión de autorizadas y entregadas no duplica solicitudes."""
    datos = _crear_pedido_con_compromisos(
        app, usuarios_api, bearer_headers, entregas=False, mixto=True
    )
    client = app.test_client()
    cupo_id = db.session.scalar(
        select(Cupo.id).where(Cupo.sector_id == datos["sector_id"])
    )

    respuesta = client.put(
        f"/api/quotas/{cupo_id}",
        json={
            "sector_id": datos["sector_id"],
            "tipo_comida_id": datos["comida_id"],
            "cantidad": 1,
        },
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )

    assert respuesta.status_code == 400


def test_puede_reducir_cupo_por_compromisos_de_dias_anteriores(
    app, usuarios_api, bearer_headers
):
    """Los compromisos históricos no bloquean una reducción posterior."""
    datos = _crear_pedido_con_compromisos(
        app,
        usuarios_api,
        bearer_headers,
        entregas=False,
        fecha=date.today() - timedelta(days=1),
    )
    client = app.test_client()
    cupo_id = db.session.scalar(
        select(Cupo.id).where(Cupo.sector_id == datos["sector_id"])
    )

    respuesta = client.put(
        f"/api/quotas/{cupo_id}",
        json={
            "sector_id": datos["sector_id"],
            "tipo_comida_id": datos["comida_id"],
            "cantidad": 1,
        },
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )

    assert respuesta.status_code == 200


def test_endpoint_aplica_la_misma_lista_a_cada_comida(app, usuarios_api, bearer_headers):
    """Cada comida indicada genera un pedido con la lista común de personas."""
    datos = _preparar_pedido(app, usuarios_api, cantidad_cupo=2)
    almuerzo = TipoComida(nombre="Almuerzo")
    db.session.add(almuerzo)
    db.session.flush()
    db.session.add(
        Cupo(
            cantidad=2,
            sector_id=datos["sector_id"],
            tipo_comida_id=almuerzo.id,
        )
    )
    db.session.commit()

    respuesta = app.test_client().post(
        "/api/requests",
        json=_payload(
            datos["personas"],
            fecha="2026-10-13",
            comidas=["desayuno", "almuerzo"],
        ),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 201
    pedidos_por_comida = {
        pedido["tipo_comida"]: pedido for pedido in respuesta.json["pedidos"]
    }
    assert set(pedidos_por_comida) == {"Desayuno", "Almuerzo"}
    for pedido in pedidos_por_comida.values():
        assert [
            solicitud["person_id"] for solicitud in pedido["solicitudes"]
        ] == datos["personas"]


def test_endpoint_rechaza_personal_separado_por_comida(
    app, usuarios_api, bearer_headers
):
    """El contrato ya no acepta listas independientes para cada comida."""
    datos = _preparar_pedido(app, usuarios_api)
    payload = _payload(datos["personas"], fecha="2026-10-13")
    payload["comidas"] = {"desayuno": [datos["personas"][0]]}

    respuesta = app.test_client().post(
        "/api/requests",
        json=payload,
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 400
    assert db.session.query(ProgramacionPedido).count() == 0


def test_endpoint_rechaza_personas_repetidas_en_la_lista(
    app, usuarios_api, bearer_headers
):
    """La lista común no acepta IDs de personas repetidos."""
    datos = _preparar_pedido(app, usuarios_api)
    persona_id = datos["personas"][0]

    respuesta = app.test_client().post(
        "/api/requests",
        json=_payload([persona_id, persona_id], fecha="2026-10-13"),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 400
    assert db.session.query(ProgramacionPedido).count() == 0


def test_endpoint_rechaza_comidas_repetidas_en_la_lista(
    app, usuarios_api, bearer_headers
):
    """La lista de comidas no acepta nombres repetidos tras normalizarlos."""
    datos = _preparar_pedido(app, usuarios_api)

    respuesta = app.test_client().post(
        "/api/requests",
        json=_payload(
            [datos["personas"][0]],
            fecha="2026-10-13",
            comidas=["desayuno", "Desayuno"],
        ),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 400
    assert db.session.query(ProgramacionPedido).count() == 0


def test_endpoint_rechaza_solicitud_duplicada_sin_crear_otro_grupo(
    app, usuarios_api, bearer_headers
):
    """Una persona no puede solicitar dos veces la misma comida en la fecha."""
    datos = _preparar_pedido(app, usuarios_api)
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    payload = _payload([datos["personas"][0]], fecha="2026-10-12")
    client = app.test_client()

    primera = client.post("/api/requests", json=payload, headers=headers)
    segunda = client.post("/api/requests", json=payload, headers=headers)

    assert primera.status_code == 201
    assert segunda.status_code == 409
    assert db.session.query(ProgramacionPedido).count() == 1


def test_regulares_de_cargas_anteriores_consumen_el_cupo(
    app, usuarios_api, bearer_headers
):
    """Solicitud.estado=False consume cupo para altas posteriores."""
    datos = _preparar_pedido(app, usuarios_api, cantidad_cupo=1)
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    client = app.test_client()

    primera = client.post(
        "/api/requests",
        json=_payload([datos["personas"][0]], fecha="2026-10-12"),
        headers=headers,
    )
    segunda = client.post(
        "/api/requests",
        json=_payload([datos["personas"][1]], fecha="2026-10-12"),
        headers=headers,
    )

    assert primera.status_code == 201
    assert segunda.status_code == 201
    solicitudes = db.session.scalars(
        select(Solicitud.estado).order_by(Solicitud.id)
    ).all()
    assert solicitudes == [False, True]
    assert segunda.json["pedidos"][0]["solicitudes"][0]["clasificacion"] == (
        "excepcion"
    )


def test_rechaza_personal_fijo_de_otro_sector(app, usuarios_api, bearer_headers):
    """El Personal Fijo solo puede pedirse desde su sector actual."""
    _datos = _preparar_pedido(app, usuarios_api)
    otro_sector = Sector(
        nombre="Laboratorio",
        descripcion="Sector ajeno",
        activo=True,
    )
    fijo = db.session.scalar(
        select(TipoPersonal).where(TipoPersonal.nombre == "Personal Fijo")
    )
    menu = db.session.scalar(select(TipoMenu).where(TipoMenu.nombre == "General"))
    persona = Personal(
        dni=30000103,
        nombre="Eva",
        apellido="Ajena",
        estado=True,
        tipo_personal=fijo,
        tipo_menu=menu,
        sector=otro_sector,
    )
    db.session.add_all([otro_sector, persona])
    db.session.commit()

    respuesta = app.test_client().post(
        "/api/requests",
        json=_payload([persona.id], fecha="2026-10-12"),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 400
    assert db.session.query(ProgramacionPedido).count() == 0


def test_rechaza_personal_inactivo(app, usuarios_api, bearer_headers):
    """Una persona inactiva no se incorpora aunque su ID exista."""
    datos = _preparar_pedido(app, usuarios_api)
    persona = db.session.get(Personal, datos["personas"][0])
    persona.estado = False
    db.session.commit()

    respuesta = app.test_client().post(
        "/api/requests",
        json=_payload([persona.id], fecha="2026-10-12"),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 400
    assert db.session.query(ProgramacionPedido).count() == 0


def test_rechaza_comida_sin_cupo_configurado(app, usuarios_api, bearer_headers):
    """No se crea ninguna programación si falta el cupo para la comida."""
    datos = _preparar_pedido(app, usuarios_api)
    cupo = db.session.scalar(select(Cupo))
    db.session.delete(cupo)
    db.session.commit()

    respuesta = app.test_client().post(
        "/api/requests",
        json=_payload([datos["personas"][0]], fecha="2026-10-12"),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 409
    assert db.session.query(ProgramacionPedido).count() == 0


def test_endpoint_toma_sector_del_jefe_y_rechaza_sector_del_cliente(
    app, usuarios_api, bearer_headers
):
    """El cliente no puede indicar el sector destino de las solicitudes."""
    datos = _preparar_pedido(app, usuarios_api)
    payload = _payload([datos["personas"][0]], fecha="2026-10-12")
    payload["sector_id"] = 999

    respuesta = app.test_client().post(
        "/api/requests",
        json=payload,
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )

    assert respuesta.status_code == 400
    assert db.session.query(ProgramacionPedido).count() == 0


def test_generar_fechas_semanales_y_mensuales_con_limite_de_mes():
    """La expansión usa intervalos semanales y ajusta fin de mes."""
    assert generar_fechas(
        "semanal", date(2026, 10, 12), date(2026, 10, 26)
    ) == [date(2026, 10, 12), date(2026, 10, 19), date(2026, 10, 26)]
    assert generar_fechas(
        "mensual", date(2026, 1, 31), date(2026, 3, 31)
    ) == [date(2026, 1, 31), date(2026, 2, 28), date(2026, 3, 31)]
