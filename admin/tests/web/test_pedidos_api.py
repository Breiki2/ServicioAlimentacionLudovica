"""Pruebas del endpoint de creación de pedidos periódicos."""

from datetime import date, timedelta

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models import (
    Autorizacion,
    Cupo,
    Estado,
    Entrega,
    Personal,
    Pedido,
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


def test_residente_no_puede_repetir_comida_en_otro_sector(
    app, usuarios_api, bearer_headers
):
    """El conflicto entre sectores identifica persona, fecha, comida y sector."""
    datos = _preparar_pedido(app, usuarios_api)
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    residente = datos["personas"][1]
    cuerpo = _payload([residente], fecha="2026-10-16")
    assert client.post("/api/requests", json=cuerpo, headers=headers).status_code == 201

    otro = Sector(nombre="Laboratorio", descripcion="Otro sector", activo=True)
    db.session.add(otro)
    db.session.flush()
    db.session.add(Cupo(sector_id=otro.id, tipo_comida_id=datos["comida_id"], cantidad=2))
    db.session.execute(
        jefes_sector.update()
        .where(jefes_sector.c.usuario_id == usuarios_api[ROL_JEFE_SERVICIO])
        .values(sector_id=otro.id)
    )
    db.session.commit()

    respuesta = client.post("/api/requests", json=cuerpo, headers=headers)
    assert respuesta.status_code == 409
    assert respuesta.json["errores"]["conflictos"] == [{
        "person_id": residente, "fecha": "2026-10-16",
        "comida": "Desayuno", "sector": "Pediatría",
    }]
    fijo_original = db.session.get(Personal, datos["personas"][0])
    fijo_otro = Personal(
        dni=30000103, nombre="Sol", apellido="Fija", estado=True,
        tipo_personal_id=fijo_original.tipo_personal_id,
        tipo_menu_id=fijo_original.tipo_menu_id, sector_id=otro.id,
    )
    db.session.add(fijo_otro)
    db.session.commit()
    pedido = client.post(
        "/api/requests", json=_payload([fijo_otro.id], fecha="2026-10-16"),
        headers=headers,
    )
    assert pedido.status_code == 201
    actualizacion = client.put(
        f"/api/requests/{pedido.json['pedidos'][0]['id']}",
        json={"personas": [fijo_otro.id, residente]}, headers=headers,
    )
    assert actualizacion.status_code == 409
    assert actualizacion.json["errores"]["conflictos"][0]["person_id"] == residente
    assert client.post(
        "/api/requests", json=_payload([residente], fecha="2026-10-17"),
        headers=headers,
    ).status_code == 201


@pytest.fixture
def pedido_editable(app, usuarios_api, bearer_headers):
    """Crea dos pedidos confirmados de una programación para probar el PUT."""
    datos = _preparar_pedido(app, usuarios_api)
    respuesta = app.test_client().post(
        "/api/requests",
        json=_payload(
            datos["personas"], fecha_inicio="2026-10-16",
            fecha_fin="2026-10-17",
        ),
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == 201
    datos["pedido_id"] = respuesta.json["pedidos"][0]["id"]
    datos["hermano_id"] = respuesta.json["pedidos"][1]["id"]
    return datos


def _solicitudes_activas(pedido_id):
    """Lee únicamente las inclusiones vigentes, ordenadas por ID."""
    return db.session.scalars(select(Solicitud).where(
        Solicitud.pedido_id == pedido_id,
        Solicitud.fecha_eliminacion.is_(None),
    ).order_by(Solicitud.id)).all()


def test_put_reemplaza_personas_y_conserva_menu_historico(
    app, usuarios_api, bearer_headers, pedido_editable,
):
    """Retira/agrega personas sin alterar otra fecha ni menús ya copiados."""
    datos = pedido_editable
    viejas = _solicitudes_activas(datos["pedido_id"])
    retirado_id, conservado_id = [s.id for s in viejas]
    menu_original = viejas[1].tipo_menu_id
    residente = db.session.get(Personal, datos["personas"][1])
    nuevo_menu = TipoMenu(nombre="Vegetariano")
    residente.tipo_menu = nuevo_menu
    nueva = Personal(
        dni=33000111, nombre="Nueva", apellido="Persona", estado=True,
        sector_id=datos["sector_id"],
        tipo_personal=viejas[0].personal.tipo_personal,
        tipo_menu=nuevo_menu,
    )
    db.session.add(nueva)
    db.session.commit()
    nueva_id, nuevo_menu_id = nueva.id, nuevo_menu.id
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    client = app.test_client()
    anterior = client.get(
        f"/api/requests/{datos['pedido_id']}", headers=headers,
    ).json
    hermano = client.get(
        f"/api/requests/{datos['hermano_id']}", headers=headers,
    ).json
    respuesta = client.put(
        f"/api/requests/{datos['pedido_id']}",
        json={"personas": [residente.id, nueva_id]}, headers=headers,
    )
    assert respuesta.status_code == 200
    detalle = respuesta.json
    assert {p["persona"]["id"] for p in detalle["personas"]} == {
        residente.id, nueva_id,
    }
    assert detalle["cantidades_pedidas"]["total"] == 2
    assert detalle["cantidades_pedidas"]["por_comida"][0]["cantidad"] == 2
    assert [
        m["cantidad"] for m in detalle["cantidades_pedidas"]["por_tipo_menu"]
    ] == [1, 1]
    assert detalle["cantidades_autorizadas"] is None
    for campo in ("id", "fecha_pedido", "tipo_comida", "sector", "estado",
                  "usuario_id", "programacion_id"):
        assert detalle[campo] == anterior[campo]
    actuales = _solicitudes_activas(datos["pedido_id"])
    assert actuales[0].id == conservado_id
    assert actuales[0].tipo_menu_id == menu_original
    assert actuales[1].tipo_menu_id == nuevo_menu_id
    assert [s.estado for s in actuales] == [False, True]
    assert db.session.get(Solicitud, retirado_id).is_deleted
    assert client.get(
        f"/api/requests/{datos['hermano_id']}", headers=headers,
    ).json == hermano


def test_put_identico_es_idempotente_y_no_se_cuenta_a_si_mismo(
    app, usuarios_api, bearer_headers, pedido_editable,
):
    """Repetir el PUT conserva los IDs y no consume el cupo dos veces."""
    datos = pedido_editable
    originales = [s.id for s in _solicitudes_activas(datos["pedido_id"])]
    for _ in range(2):
        respuesta = app.test_client().put(
            f"/api/requests/{datos['pedido_id']}",
            json={"personas": datos["personas"]},
            headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
        )
        assert respuesta.status_code == 200
        actuales = _solicitudes_activas(datos["pedido_id"])
        assert [s.id for s in actuales] == originales
        assert [s.estado for s in actuales] == [False, True]
    assert db.session.scalar(select(Solicitud).where(
        Solicitud.pedido_id == datos["pedido_id"],
        Solicitud.fecha_eliminacion.is_not(None),
    )) is None


@pytest.mark.parametrize("duplicar", [False, True])
def test_put_respeta_regulares_y_duplicados_de_otros_pedidos(
    app, usuarios_api, bearer_headers, pedido_editable, duplicar,
):
    """Calcula cupo y duplicados excluyendo solo el pedido editado."""
    datos = pedido_editable
    persona = db.session.get(Personal, datos["personas"][0])
    nueva = Personal(
        dni=33000112, nombre="Otra", apellido="Persona", estado=True,
        sector_id=datos["sector_id"], tipo_personal=persona.tipo_personal,
        tipo_menu=persona.tipo_menu,
    )
    cupo = db.session.scalar(select(Cupo))
    cupo.cantidad = 2
    db.session.add(nueva)
    db.session.commit()
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    client = app.test_client()
    otro = client.post(
        "/api/requests", json=_payload([nueva.id], fecha="2026-10-16"),
        headers=headers,
    )
    assert otro.status_code == 201
    otra_solicitud_id = otro.json["pedidos"][0]["solicitudes"][0]["id"]
    assert db.session.get(Solicitud, otra_solicitud_id).estado is False
    cupo.cantidad = 1
    db.session.commit()
    persona_id = nueva.id if duplicar else datos["personas"][1]
    respuesta = client.put(
        f"/api/requests/{datos['pedido_id']}",
        json={"personas": [persona_id]}, headers=headers,
    )
    assert respuesta.status_code == (409 if duplicar else 200)
    actuales = _solicitudes_activas(datos["pedido_id"])
    if duplicar:
        assert [s.personal_id for s in actuales] == datos["personas"]
        assert [s.estado for s in actuales] == [False, True]
    else:
        assert [s.personal_id for s in actuales] == [persona_id]
        assert actuales[0].estado is True
    assert db.session.get(Solicitud, otra_solicitud_id).estado is False


@pytest.mark.parametrize("cuerpo", [
    None, [], {}, {"personas": []}, {"personas": "1"},
    {"personas": [1, 1]}, {"personas": [True]}, {"personas": [0]},
    {"personas": [-1]}, {"personas": [1.5]}, {"personas": [None]},
    {"personas": ["9" * 5000]},
    {"personas": [1], "sector_id": 2},
    {"personas": [1], "fecha": "2026-10-17"},
    {"personas": [1], "comidas": ["cena"]},
    {"personas": [1], "cantidades_autorizadas": {"total": 2}},
])
def test_put_valida_reemplazo_completo_sin_cambios_parciales(
    app, usuarios_api, bearer_headers, pedido_editable, cuerpo,
):
    """Rechaza listas inválidas y campos ajenos sin modificar solicitudes."""
    datos = pedido_editable
    respuesta = app.test_client().put(
        f"/api/requests/{datos['pedido_id']}", json=cuerpo,
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == 400
    assert respuesta.json["errores"]
    actuales = _solicitudes_activas(datos["pedido_id"])
    assert [s.personal_id for s in actuales] == datos["personas"]


@pytest.mark.parametrize("condicion,status", [
    ("inexistente", 404), ("inactiva", 400), ("eliminada", 400),
    ("sector_ajeno", 400),
])
def test_put_valida_personal(
    app, usuarios_api, bearer_headers, pedido_editable, condicion, status,
):
    """Aplica las reglas de personal activo y Fijo/Residente del alta."""
    datos = pedido_editable
    persona = db.session.get(Personal, datos["personas"][0])
    persona_id = persona.id
    if condicion == "inexistente":
        persona_id = 99999
    elif condicion == "inactiva":
        persona.estado = False
    elif condicion == "eliminada":
        persona.delete()
    else:
        persona.sector = Sector(nombre="Ajeno", descripcion="Otro sector")
    db.session.commit()
    respuesta = app.test_client().put(
        f"/api/requests/{datos['pedido_id']}",
        json={"personas": [persona_id]},
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == status
    assert len(_solicitudes_activas(datos["pedido_id"])) == 2


@pytest.mark.parametrize("rol", [
    ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR, ROL_ADMINISTRADOR,
])
def test_put_solo_jefe(app, usuarios_api, bearer_headers, rol):
    """El rol se comprueba antes de buscar el pedido o validar el cuerpo."""
    respuesta = app.test_client().put(
        "/api/requests/99999", json=[],
        headers=bearer_headers(usuarios_api[rol]),
    )
    assert respuesta.status_code == 403


@pytest.mark.parametrize("caso,status", [
    ("inexistente", 404), ("id_fuera_de_rango", 404), ("eliminado", 404),
    ("sector_ajeno", 403), ("sector_inactivo", 403), ("sin_sector", 403),
    ("autorizado", 409), ("rechazado", 409), ("sin_cupo", 409),
])
def test_put_controla_pedido_sector_y_estado(
    app, usuarios_api, bearer_headers, pedido_editable, caso, status,
):
    """Solo modifica un pedido vigente, del propio sector y confirmado."""
    datos = pedido_editable
    pedido = db.session.get(Pedido, datos["pedido_id"])
    request_id = pedido.id
    if caso == "inexistente":
        request_id = 99999
    elif caso == "id_fuera_de_rango":
        request_id = 2**63
    elif caso == "eliminado":
        pedido.delete()
    elif caso == "sector_ajeno":
        pedido.Sector = Sector(nombre="Ajeno", descripcion="Otro sector")
    elif caso == "sector_inactivo":
        pedido.Sector.activo = False
    elif caso == "sin_sector":
        db.session.execute(jefes_sector.delete())
    elif caso == "sin_cupo":
        db.session.delete(db.session.scalar(select(Cupo)))
    else:
        pedido.Estado = Estado(nombre=caso.capitalize())
    db.session.commit()
    respuesta = app.test_client().put(
        f"/api/requests/{request_id}",
        json={"personas": datos["personas"]},
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == status
    assert len(_solicitudes_activas(datos["pedido_id"])) == 2


@pytest.mark.parametrize("historial", ["autorizada", "denegada", "entregada"])
def test_put_no_modifica_historial_aun_si_estado_es_confirmado(
    app, usuarios_api, bearer_headers, pedido_editable, historial,
):
    """Protege autorizaciones y entregas ante un estado incoherente."""
    datos = pedido_editable
    solicitud = _solicitudes_activas(datos["pedido_id"])[0]
    if historial == "entregada":
        solicitud.entrega = Entrega(
            personal_id=solicitud.personal_id,
            usuario_id=usuarios_api[ROL_SECTOR_COMEDOR],
        )
    else:
        db.session.add(Autorizacion(
            solicitud_id=solicitud.id, autorizada=historial == "autorizada",
            user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
        ))
    db.session.commit()
    respuesta = app.test_client().put(
        f"/api/requests/{datos['pedido_id']}",
        json={"personas": datos["personas"][1:]},
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == 409
    assert len(_solicitudes_activas(datos["pedido_id"])) == 2
    if historial == "entregada":
        assert solicitud.entrega_id is not None
    else:
        assert db.session.scalar(select(Autorizacion)).autorizada == (
            historial == "autorizada"
        )


@pytest.mark.parametrize("integridad,status", [(True, 409), (False, 500)])
def test_put_rollback_si_falla_commit(
    app, usuarios_api, bearer_headers, pedido_editable, monkeypatch,
    integridad, status,
):
    """Revierte bajas y recálculos ya enviados por flush si el commit falla."""
    datos = pedido_editable
    originales = [
        (s.id, s.estado) for s in _solicitudes_activas(datos["pedido_id"])
    ]

    def fallar_commit():
        """Simula un conflicto de integridad o un error de persistencia."""
        if integridad:
            raise IntegrityError("commit", {}, Exception("conflicto"))
        raise RuntimeError("fallo de persistencia")

    monkeypatch.setattr(db.session, "commit", fallar_commit)
    respuesta = app.test_client().put(
        f"/api/requests/{datos['pedido_id']}",
        json={"personas": datos["personas"][1:]},
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == status
    actuales = _solicitudes_activas(datos["pedido_id"])
    assert [(s.id, s.estado) for s in actuales] == originales


def test_delete_sigue_funcionando_con_bloqueo_de_pedido(
    app, usuarios_api, bearer_headers, pedido_editable,
):
    """La baja comparte el bloqueo con PUT y conserva su comportamiento."""
    datos = pedido_editable
    respuesta = app.test_client().delete(
        f"/api/requests/{datos['pedido_id']}",
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == 200
    assert not _solicitudes_activas(datos["pedido_id"])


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
