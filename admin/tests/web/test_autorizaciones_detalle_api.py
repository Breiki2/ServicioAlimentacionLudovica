"""Pruebas del detalle, la autorización, el rechazo y la corrección."""

from datetime import datetime, time, timedelta

import pytest
from sqlalchemy import select

from core.authorizations import horarios
from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
    ZONA_HOSPITAL,
)
from core.database import db
from core.models import (
    Autorizacion, Entrega, Estado, Pedido, Personal, Sector, Solicitud,
    TipoComida, TipoMenu, TipoPersonal,
)

HOY = datetime.now(ZONA_HOSPITAL).date()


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


def _version(app, usuarios_api, bearer_headers, pedido_id):
    """Lee la fecha de modificación que el portal reenvía al autorizar."""
    return _detalle(
        app, usuarios_api, bearer_headers, pedido_id
    ).json["pedido"]["fecha_modificacion"]


def _autorizar_api(app, usuarios_api, bearer_headers, pedido_id, cuerpo,
                   rol=ROL_SERVICIO_ALIMENTACION):
    """Envía las decisiones nominadas de un pedido."""
    return app.test_client().put(
        f"/api/authorizations/{pedido_id}", json=cuerpo,
        headers=bearer_headers(usuarios_api[rol]),
    )


def _cuerpo(solicitudes, decisiones, version):
    """Arma el cuerpo del PUT con una decisión por solicitud."""
    return {
        "fecha_modificacion": version,
        "solicitudes": [
            {"solicitud_id": s.id, "autorizada": d}
            for s, d in zip(solicitudes, decisiones)
        ],
    }


def test_autoriza_por_persona_y_comida_conservando_el_pedido(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Registra cada decisión con operador y fecha sin tocar las solicitudes."""
    datos = crear_pedido(dias=1)
    pedido_id = datos["pedido"].id
    version = _version(app, usuarios_api, bearer_headers, pedido_id)
    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, pedido_id,
        _cuerpo(datos["solicitudes"], (True, False, True), version),
    )
    assert respuesta.status_code == 200, respuesta.json
    pedido = respuesta.json["pedido"]
    assert pedido["estado"]["nombre"] == "Autorizado"
    assert pedido["cantidades_pedidas"]["total"] == 3
    assert pedido["cantidades_autorizadas"]["total"] == 2
    assert pedido["cantidades_autorizadas"]["no_autorizadas"] == 1

    db.session.expire_all()
    filas = db.session.scalars(
        select(Autorizacion).order_by(Autorizacion.solicitud_id)
    ).all()
    assert [a.autorizada for a in filas] == [True, False, True]
    assert {a.user_id for a in filas} == {
        usuarios_api[ROL_SERVICIO_ALIMENTACION]
    }
    assert all(a.fecha_autorizacion for a in filas)
    # El pedido original (personas, comidas y menús) no cambia.
    solicitudes = db.session.scalars(
        select(Solicitud).where(Solicitud.pedido_id == pedido_id)
    ).all()
    assert len(solicitudes) == 3
    assert all(s.fecha_eliminacion is None for s in solicitudes)


def test_autorizar_exige_la_version_del_pedido(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Sin fecha de modificación (o inválida) responde 400."""
    datos = crear_pedido()
    for version in (None, "", "ayer"):
        respuesta = _autorizar_api(
            app, usuarios_api, bearer_headers, datos["pedido"].id,
            _cuerpo(datos["solicitudes"], (True, True, True), version),
        )
        assert respuesta.status_code == 400
        assert "fecha_modificacion" in respuesta.json["errores"]


def test_autorizar_un_pedido_modificado_responde_409(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Si el Jefe cambió el pedido después de abrirlo, no se registra nada."""
    datos = crear_pedido()
    pedido = datos["pedido"]
    version = _version(app, usuarios_api, bearer_headers, pedido.id)
    pedido.fecha_modificacion = datetime(2030, 1, 1, 12, 0)
    db.session.commit()

    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, pedido.id,
        _cuerpo(datos["solicitudes"], (True, True, True), version),
    )
    assert respuesta.status_code == 409
    assert respuesta.json["fecha_modificacion"].startswith("2030-01-01")
    db.session.expire_all()
    assert db.session.query(Autorizacion).count() == 0


def test_no_se_autorizan_pedidos_de_dias_anteriores(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Un período anterior es de solo lectura también en el backend."""
    datos = crear_pedido(dias=-1)
    version = _version(app, usuarios_api, bearer_headers, datos["pedido"].id)
    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, datos["pedido"].id,
        _cuerpo(datos["solicitudes"], (True, True, True), version),
    )
    assert respuesta.status_code == 409
    assert "anteriores" in respuesta.json["error"]


def test_autorizar_exige_una_decision_por_solicitud(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Las decisiones son nominadas: no alcanza con una parte del pedido."""
    datos = crear_pedido()
    version = _version(app, usuarios_api, bearer_headers, datos["pedido"].id)
    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, datos["pedido"].id,
        _cuerpo(datos["solicitudes"][:2], (True, True), version),
    )
    assert respuesta.status_code == 400
    assert respuesta.json["solicitudes"] == [datos["solicitudes"][2].id]


@pytest.mark.parametrize(
    "rol", [ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_ADMINISTRADOR]
)
def test_autorizar_solo_servicio_de_alimentacion(
    app, usuarios_api, bearer_headers, crear_pedido, rol,
):
    """Los demás roles reciben 403 antes de validar el cuerpo."""
    datos = crear_pedido()
    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, datos["pedido"].id, {}, rol=rol,
    )
    assert respuesta.status_code == 403


def _rechazar_api(app, usuarios_api, bearer_headers, pedido_id, cuerpo,
                  rol=ROL_SERVICIO_ALIMENTACION):
    """Solicita el rechazo completo de un pedido."""
    return app.test_client().post(
        f"/api/authorizations/{pedido_id}/reject", json=cuerpo,
        headers=bearer_headers(usuarios_api[rol]),
    )


@pytest.mark.parametrize(
    "cuerpo", [None, {}, {"motivo": ""}, {"motivo": "   "}, {"motivo": 5},
               {"motivo": "ok"}, {"motivo": "x" * 256}],
)
def test_rechazo_sin_motivo_valido_responde_400(
    app, usuarios_api, bearer_headers, crear_pedido, cuerpo,
):
    """El motivo es obligatorio: sin él no se modifica el pedido."""
    datos = crear_pedido()
    respuesta = _rechazar_api(
        app, usuarios_api, bearer_headers, datos["pedido"].id, cuerpo
    )
    assert respuesta.status_code == 400
    assert "motivo" in respuesta.json["errores"]
    db.session.expire_all()
    assert db.session.get(Pedido, datos["pedido"].id).Estado.nombre == (
        "Confirmado"
    )
    assert db.session.query(Autorizacion).count() == 0


def test_rechazo_con_motivo_registra_y_conserva_historial(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Guarda el motivo, deniega cada solicitud y no borra decisiones previas."""
    datos = crear_pedido(dias=1)
    pedido_id = datos["pedido"].id
    _autorizar(usuarios_api, datos["solicitudes"][:1], (False,))
    respuesta = _rechazar_api(
        app, usuarios_api, bearer_headers, pedido_id,
        {"motivo": "  Sin   cupo para  esa fecha "},
    )
    assert respuesta.status_code == 200, respuesta.json
    pedido = respuesta.json["pedido"]
    assert pedido["estado"]["nombre"] == "Rechazado"
    assert pedido["motivo_rechazo"] == "Sin cupo para esa fecha"
    assert pedido["cantidades_autorizadas"]["total"] == 0
    assert pedido["cantidades_pedidas"]["total"] == 3
    db.session.expire_all()
    # 1 decisión previa + 3 del rechazo: el historial no se sobrescribe.
    assert db.session.query(Autorizacion).count() == 4
    detalle = _detalle(app, usuarios_api, bearer_headers, pedido_id)
    assert detalle.json["pedido"]["motivo_rechazo"] == "Sin cupo para esa fecha"


def test_jefe_ve_el_motivo_en_su_pedido(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """El motivo también se devuelve en GET /api/requests/{id}."""
    from core.models.jefe_sector import jefes_sector

    datos = crear_pedido(dias=1)
    db.session.execute(jefes_sector.insert().values(
        usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
        sector_id=datos["pedido"].sector_id,
    ))
    db.session.commit()
    _rechazar_api(
        app, usuarios_api, bearer_headers, datos["pedido"].id,
        {"motivo": "Pedido duplicado"},
    )
    respuesta = app.test_client().get(
        f"/api/requests/{datos['pedido'].id}",
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == 200, respuesta.json
    assert respuesta.json["motivo_rechazo"] == "Pedido duplicado"


@pytest.mark.parametrize(
    "dias,estado,error",
    [
        (-1, "Confirmado", "anteriores"),
        (0, "Rechazado", "ya fue rechazado"),
        (0, "Autorizado", "ya autorizado"),
    ],
)
def test_rechazo_de_pedidos_no_rechazables_responde_409(
    app, usuarios_api, bearer_headers, crear_pedido, dias, estado, error,
):
    """Días anteriores, rechazados o autorizados no se rechazan."""
    datos = crear_pedido(dias=dias, estado=estado)
    respuesta = _rechazar_api(
        app, usuarios_api, bearer_headers, datos["pedido"].id,
        {"motivo": "Motivo válido"},
    )
    assert respuesta.status_code == 409
    assert error in respuesta.json["error"]


@pytest.mark.parametrize(
    "rol", [ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_ADMINISTRADOR]
)
def test_rechazar_solo_servicio_de_alimentacion(
    app, usuarios_api, bearer_headers, crear_pedido, rol,
):
    """Los demás roles reciben 403."""
    datos = crear_pedido()
    respuesta = _rechazar_api(
        app, usuarios_api, bearer_headers, datos["pedido"].id,
        {"motivo": "Motivo válido"}, rol=rol,
    )
    assert respuesta.status_code == 403


def test_rechazo_con_version_vieja_responde_409(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Si se envía la versión y el pedido cambió, no se rechaza."""
    datos = crear_pedido()
    pedido = datos["pedido"]
    version = _version(app, usuarios_api, bearer_headers, pedido.id)
    pedido.fecha_modificacion = datetime(2030, 1, 1, 12, 0)
    db.session.commit()
    respuesta = _rechazar_api(
        app, usuarios_api, bearer_headers, pedido.id,
        {"motivo": "Motivo válido", "fecha_modificacion": version},
    )
    assert respuesta.status_code == 409
    db.session.expire_all()
    assert db.session.get(Pedido, pedido.id).motivo_rechazo is None

    respuesta = _rechazar_api(
        app, usuarios_api, bearer_headers, pedido.id,
        {"motivo": "Motivo válido",
         "fecha_modificacion": _version(app, usuarios_api, bearer_headers, pedido.id)},
    )
    assert respuesta.status_code == 200


def test_corrige_autorizacion_y_conserva_historial_y_pedido(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Un pedido autorizado futuro se corrige y conserva las decisiones anteriores."""
    datos = crear_pedido(dias=1, estado="Autorizado")
    _autorizar(usuarios_api, datos["solicitudes"], (True, True, False))
    pedido_id = datos["pedido"].id
    version = _version(app, usuarios_api, bearer_headers, pedido_id)
    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, pedido_id,
        _cuerpo(datos["solicitudes"], (True, False, True), version),
    )
    assert respuesta.status_code == 200, respuesta.json
    assert "corregida" in respuesta.json["message"]
    pedido = respuesta.json["pedido"]
    assert pedido["estado"]["nombre"] == "Autorizado"
    assert pedido["cantidades_pedidas"]["total"] == 3
    assert pedido["cantidades_autorizadas"]["total"] == 2

    db.session.expire_all()
    historial = db.session.scalars(
        select(Autorizacion).order_by(Autorizacion.id)
    ).all()
    # 3 decisiones originales + 2 correcciones (la primera no cambió).
    assert len(historial) == 5
    assert [(a.solicitud_id, a.autorizada) for a in historial[3:]] == [
        (datos["solicitudes"][1].id, False),
        (datos["solicitudes"][2].id, True),
    ]
    assert all(
        a.user_id == usuarios_api[ROL_SERVICIO_ALIMENTACION]
        and a.fecha_autorizacion for a in historial[3:]
    )


@pytest.mark.parametrize(
    "dias,estado,entregar,error",
    [
        (0, "Autorizado", True, "entregadas"),
        (-1, "Autorizado", False, "anteriores"),
        (0, "Rechazado", False, "rechazado"),
    ],
)
def test_no_se_corrige_con_entregas_dia_anterior_o_rechazado(
    app, usuarios_api, bearer_headers, crear_pedido, dias, estado, entregar,
    error,
):
    """Con entregas, de un día anterior o rechazado: 409 sin cambios."""
    datos = crear_pedido(dias=dias, estado=estado)
    _autorizar(usuarios_api, datos["solicitudes"], (True, True, True))
    if entregar:
        _entregar(usuarios_api, datos["solicitudes"][0], datos["personas"][0])
    version = _version(app, usuarios_api, bearer_headers, datos["pedido"].id)
    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, datos["pedido"].id,
        _cuerpo(datos["solicitudes"], (False, False, False), version),
    )
    assert respuesta.status_code == 409
    assert error in respuesta.json["error"]
    db.session.expire_all()
    assert db.session.query(Autorizacion).count() == 3


def test_correccion_concurrente_responde_409(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Si otro usuario corrigió antes, la versión ya no coincide."""
    datos = crear_pedido(estado="Autorizado")
    _autorizar(usuarios_api, datos["solicitudes"], (True, True, True))
    pedido = datos["pedido"]
    version = _version(app, usuarios_api, bearer_headers, pedido.id)
    pedido.fecha_modificacion = datetime(2030, 1, 1, 12, 0)
    db.session.commit()
    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, pedido.id,
        _cuerpo(datos["solicitudes"], (False, True, True), version),
    )
    assert respuesta.status_code == 409
    assert "cambió" in respuesta.json["error"]
    db.session.expire_all()
    assert db.session.query(Autorizacion).count() == 3


def test_autorizar_sin_ninguna_comida_marcada_responde_400(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Sin ninguna autorizada sería un rechazo total sin motivo: no se permite."""
    datos = crear_pedido()
    pedido_id = datos["pedido"].id
    version = _version(app, usuarios_api, bearer_headers, pedido_id)
    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, pedido_id,
        _cuerpo(datos["solicitudes"], (False, False, False), version),
    )
    assert respuesta.status_code == 400
    assert "solicitudes" in respuesta.json["errores"]
    db.session.expire_all()
    assert db.session.query(Autorizacion).count() == 0
    assert db.session.get(Pedido, pedido_id).Estado.nombre == "Confirmado"


def test_corregir_permite_cancelar_toda_la_autorizacion(
    app, usuarios_api, bearer_headers, crear_pedido,
):
    """Se revocan todas las autorizaciones y se conserva el pedido original."""
    datos = crear_pedido(dias=1, estado="Autorizado")
    _autorizar(usuarios_api, datos["solicitudes"][:2], (True, True))
    pedido_id = datos["pedido"].id
    version = _version(app, usuarios_api, bearer_headers, pedido_id)
    respuesta = _autorizar_api(
        app, usuarios_api, bearer_headers, pedido_id,
        _cuerpo(datos["solicitudes"], (False, False, False), version),
    )
    assert respuesta.status_code == 200
    pedido = respuesta.json["pedido"]
    assert pedido["cantidades_pedidas"]["total"] == 3
    assert pedido["cantidades_autorizadas"]["total"] == 0
    assert pedido["cantidades_autorizadas"]["no_autorizadas"] == 3
    db.session.expire_all()
    assert db.session.query(Autorizacion).count() == 5


def test_correccion_bloquea_solo_la_comida_en_servicio(
    app, usuarios_api, bearer_headers, crear_pedido, monkeypatch,
):
    """El horario impide cambiar una comida y deja corregir las demás."""
    class RelojAlmuerzo(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls.combine(HOY, time(11), tz)

    monkeypatch.setattr(horarios, "datetime", RelojAlmuerzo)
    datos = crear_pedido(estado="Autorizado")
    _autorizar(usuarios_api, datos["solicitudes"], (True, True, False))
    pedido_id = datos["pedido"].id
    pedido = _detalle(app, usuarios_api, bearer_headers, pedido_id).json["pedido"]
    assert [s["correccion_bloqueada"] for s in pedido["solicitudes"]] == [
        True, False, True,
    ]
    version = pedido["fecha_modificacion"]
    bloqueada = _autorizar_api(
        app, usuarios_api, bearer_headers, pedido_id,
        _cuerpo(datos["solicitudes"], (False, False, False), version),
    )
    assert bloqueada.status_code == 409
    assert "franja horaria" in bloqueada.json["error"]
    assert db.session.query(Autorizacion).count() == 3

    permitida = _autorizar_api(
        app, usuarios_api, bearer_headers, pedido_id,
        _cuerpo(datos["solicitudes"], (True, False, False), version),
    )
    assert permitida.status_code == 200
    assert permitida.json["pedido"]["cantidades_autorizadas"]["total"] == 1


def test_franja_nocturna_cruza_medianoche(app):
    """Una franja que cruza la medianoche termina al inicio de la siguiente."""
    manana = HOY + timedelta(days=1)
    assert horarios.comidas_en_servicio(
        HOY, datetime.combine(manana, time(5, 59), ZONA_HOSPITAL)
    ) == {"cena"}
    assert horarios.comidas_en_servicio(
        HOY, datetime.combine(manana, time(6), ZONA_HOSPITAL)
    ) == set()
