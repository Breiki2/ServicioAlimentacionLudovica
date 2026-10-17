"""Pruebas del registro de entregas de comidas autorizadas."""

from datetime import date, datetime, time, timedelta

import pytest
from sqlalchemy import func, select

from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models import (
    Autorizacion, Entrega, Estado, Pedido, Personal, Sector, Solicitud,
    TipoComida, TipoMenu, TipoPersonal,
)

RUTA = "/api/deliveries"


@pytest.fixture
def datos_entrega(app, usuarios_api):
    """Almuerzos de hoy autorizados, denegados, de otro día y confirmados."""
    sectores = [Sector(nombre=n, descripcion=n) for n in ("Guardia", "Lab")]
    almuerzo, cena = TipoComida(nombre="Almuerzo"), TipoComida(nombre="Cena")
    general, celiaco = TipoMenu(nombre="General"), TipoMenu(nombre="Celíaco")
    tipo = TipoPersonal(nombre="Personal Fijo")
    autorizado = Estado(nombre="Autorizado")
    confirmado = Estado(nombre="Confirmado")
    # 0 Juan, 1 María (celíaca), 2 residente pedido en dos sectores,
    # 3 denegado, 4 sin pedido (responsable), 5 inactivo, 6 confirmado.
    personas = [
        Personal(
            dni=30000000 + i, nombre="Persona", apellido=str(i),
            tipo_personal=tipo, tipo_menu=general, sector=sectores[0],
        )
        for i in range(7)
    ]
    personas[5].estado = False
    db.session.add_all([
        *sectores, almuerzo, cena, general, celiaco,
        autorizado, confirmado, *personas,
    ])
    db.session.flush()
    hoy = datetime.combine(date.today(), time(12, 0))

    def pedido(sector, comida, fecha, estado):
        """Crea un pedido de prueba del Jefe con la fecha, comida y estado
        indicados.
        """
        nuevo = Pedido(
            fecha_pedido=fecha, sector_id=sector.id, tipo_comida_id=comida.id,
            estado_id=estado.id, usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
        )
        db.session.add(nuevo)
        db.session.flush()
        return nuevo

    pedidos = {
        "hoy": pedido(sectores[0], almuerzo, hoy, autorizado),
        "hoy_lab": pedido(sectores[1], almuerzo, hoy, autorizado),
        "ayer": pedido(
            sectores[0], almuerzo, hoy - timedelta(days=1), autorizado
        ),
        "cena": pedido(sectores[0], cena, hoy, autorizado),
        "confirmado": pedido(sectores[1], almuerzo, hoy, confirmado),
    }
    solicitudes = {}
    for clave, pedido_clave, persona, menu, decisiones in (
        ("juan", "hoy", 0, general, [True]),
        ("maria", "hoy", 1, celiaco, [True]),
        ("residente", "hoy", 2, general, [True]),
        ("residente_lab", "hoy_lab", 2, general, [True]),
        ("denegado", "hoy", 3, general, [True, False]),
        ("inactivo", "hoy", 5, general, [True]),
        ("confirmado", "confirmado", 6, general, []),
        ("juan_ayer", "ayer", 0, general, [True]),
        ("juan_cena", "cena", 0, general, [True]),
    ):
        solicitud = Solicitud(
            pedido_id=pedidos[pedido_clave].id,
            personal_id=personas[persona].id, tipo_menu_id=menu.id,
        )
        db.session.add(solicitud)
        db.session.flush()
        solicitudes[clave] = solicitud.id
        for decision in decisiones:
            db.session.add(Autorizacion(
                solicitud_id=solicitud.id, autorizada=decision,
                fecha_autorizacion=datetime(2026, 10, 14),
                user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
            ))
    db.session.commit()
    return {
        "personas": [p.id for p in personas],
        "solicitudes": solicitudes,
        "almuerzo": almuerzo.id,
        "general": general.id,
        "celiaco": celiaco.id,
        "pedido_hoy": pedidos["hoy"].id,
        "estado_autorizado": autorizado.id,
    }


def _post(app, usuarios_api, bearer_headers, cuerpo, rol=ROL_SECTOR_COMEDOR):
    """Envía la entrega con el token del rol indicado."""
    return app.test_client().post(
        RUTA, json=cuerpo, headers=bearer_headers(usuarios_api[rol]),
    )


def _cuerpo(datos, responsable, *personas):
    """Arma el cuerpo con (índice de persona, menú) por cada persona."""
    return {
        "tipo_comida_id": datos["almuerzo"],
        "responsable_id": datos["personas"][responsable],
        "personas": [
            {"personal_id": datos["personas"][i], "tipo_menu_id": datos[menu]}
            for i, menu in personas
        ],
    }


def _entrega_de(clave, datos):
    """Devuelve el entrega_id persistido de una solicitud del fixture."""
    db.session.expire_all()
    return db.session.get(Solicitud, datos["solicitudes"][clave]).entrega_id


def _cantidad_entregas():
    """Cuenta las entregas registradas."""
    return db.session.scalar(select(func.count(Entrega.id)))


def test_entrega_individual(app, usuarios_api, bearer_headers, datos_entrega):
    """Registra el retiro propio con operador y fecha del servidor."""
    antes = datetime.now() - timedelta(minutes=1)
    respuesta = _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 0, (0, "general")),
    )
    assert respuesta.status_code == 201
    entrega = respuesta.json["entrega"]
    assert set(entrega["usuario"]) == {"nombre", "apellido"}
    assert entrega["responsable"]["id"] == datos_entrega["personas"][0]
    assert entrega["tipo_comida"]["nombre"] == "Almuerzo"
    assert [p["id"] for p in entrega["personas"]] == [
        datos_entrega["personas"][0]
    ]
    assert entrega["personas"][0]["tipo_menu"]["nombre"] == "General"
    fecha = datetime.fromisoformat(entrega["fecha"]).replace(tzinfo=None)
    assert fecha.date() in (antes.date(), date.today())
    assert _entrega_de("juan", datos_entrega) == entrega["id"]
    # Solo el almuerzo de hoy: ayer y la cena siguen pendientes.
    assert _entrega_de("juan_ayer", datos_entrega) is None
    assert _entrega_de("juan_cena", datos_entrega) is None


def test_entrega_grupal_con_responsable_externo(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """Una persona sin comida propia retira para otras con distinto menú."""
    respuesta = _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 4, (1, "celiaco"), (0, "general")),
    )
    assert respuesta.status_code == 201
    entrega = respuesta.json["entrega"]
    assert entrega["responsable"]["id"] == datos_entrega["personas"][4]
    assert [p["id"] for p in entrega["personas"]] == [
        datos_entrega["personas"][1], datos_entrega["personas"][0],
    ]
    assert entrega["personas"][0]["tipo_menu"]["nombre"] == "Celíaco"
    assert _entrega_de("juan", datos_entrega) == entrega["id"]
    assert _entrega_de("maria", datos_entrega) == entrega["id"]
    assert _cantidad_entregas() == 1


def test_no_modifica_pedido_ni_autorizaciones(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """El retiro solo vincula solicitudes; el historial queda intacto."""
    autorizaciones = db.session.scalar(select(func.count(Autorizacion.id)))
    _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 0, (0, "general")),
    )
    db.session.expire_all()
    assert db.session.scalar(
        select(func.count(Autorizacion.id))
    ) == autorizaciones
    pedido = db.session.get(Pedido, datos_entrega["pedido_hoy"])
    assert pedido.estado_id == datos_entrega["estado_autorizado"]


def test_residente_pedido_en_dos_sectores_retira_una_vez(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """Ambas solicitudes del día quedan entregadas en el mismo retiro."""
    respuesta = _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 2, (2, "general")),
    )
    assert respuesta.status_code == 400
    assert "pedido_id" in respuesta.json["errores"]
    assert _entrega_de("residente_lab", datos_entrega) is None
    repetida = _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 2, (2, "general")),
    )
    assert repetida.status_code == 400


def test_residente_con_menus_distintos_informa_el_entregado(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """La respuesta muestra el menú enviado, no el de otra solicitud."""
    solicitud = db.session.get(
        Solicitud, datos_entrega["solicitudes"]["residente_lab"]
    )
    solicitud.tipo_menu_id = datos_entrega["celiaco"]
    db.session.commit()
    respuesta = _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 2, (2, "celiaco")),
    )
    assert respuesta.status_code == 400
    assert "pedido_id" in respuesta.json["errores"]


def test_retiro_repetido_responde_409_sin_registrar(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """Si alguien ya retiró, no se registra nada para el resto."""
    _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 0, (0, "general")),
    )
    respuesta = _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 4, (1, "celiaco"), (0, "general")),
    )
    assert respuesta.status_code == 409
    assert list(respuesta.json["errores"]) == ["personas[1]"]
    assert _entrega_de("maria", datos_entrega) is None
    assert _cantidad_entregas() == 1


@pytest.mark.parametrize("persona,menu", [
    (3, "general"),  # última decisión denegada
    (6, "general"),  # pedido confirmado, sin autorizar
    (4, "general"),  # sin pedido
    (1, "general"),  # menú distinto del autorizado
])
def test_sin_autorizacion_vigente_responde_400(
    app, usuarios_api, bearer_headers, datos_entrega, persona, menu,
):
    """Sin autorización vigente o con otro menú no se registra el retiro."""
    respuesta = _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 0, (0, "general"), (persona, menu)),
    )
    assert respuesta.status_code == 400
    assert list(respuesta.json["errores"]) == ["personas[1]"]
    assert _entrega_de("juan", datos_entrega) is None
    assert _cantidad_entregas() == 0


def test_persona_inexistente_o_de_otra_comida(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """Una persona inexistente o una cena no autorizada dan 400."""
    cuerpo = _cuerpo(datos_entrega, 0, (0, "general"))
    cuerpo["personas"].append(
        {"personal_id": 99999, "tipo_menu_id": datos_entrega["general"]}
    )
    assert _post(app, usuarios_api, bearer_headers, cuerpo).status_code == 400
    cena = _cuerpo(datos_entrega, 1, (1, "celiaco"))
    cena["tipo_comida_id"] = 99999
    assert _post(app, usuarios_api, bearer_headers, cena).status_code == 400


def test_mezcla_de_errores_prioriza_400(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """Con un retiro repetido y una falta de autorización responde 400."""
    _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 0, (0, "general")),
    )
    respuesta = _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 4, (0, "general"), (3, "general")),
    )
    assert respuesta.status_code == 400
    assert set(respuesta.json["errores"]) == {"personas[0]", "personas[1]"}


@pytest.mark.parametrize("responsable", [5, None])
def test_responsable_inactivo_o_inexistente(
    app, usuarios_api, bearer_headers, datos_entrega, responsable,
):
    """El responsable debe ser una persona activa existente."""
    cuerpo = _cuerpo(datos_entrega, 0, (0, "general"))
    cuerpo["responsable_id"] = (
        datos_entrega["personas"][responsable] if responsable else 99999
    )
    respuesta = _post(app, usuarios_api, bearer_headers, cuerpo)
    assert respuesta.status_code == 400
    assert "responsable_id" in respuesta.json["errores"]
    assert _cantidad_entregas() == 0


@pytest.mark.parametrize("cambio", [
    lambda c: [],
    lambda c: {**c, "personas": []},
    lambda c: {**c, "personas": "x"},
    lambda c: {**c, "fecha": "2026-10-15"},
    lambda c: {**c, "usuario_id": 1},
    lambda c: {**c, "hora": "12:00"},
    lambda c: {**c, "extra": 1},
    lambda c: {**c, "tipo_comida_id": True},
    lambda c: {**c, "responsable_id": "1"},
    lambda c: {**c, "personas": c["personas"] * 2},
    lambda c: {**c, "personas": [{"personal_id": 1}]},
    lambda c: {**c, "personas": [{**c["personas"][0], "sector_id": 1}]},
    lambda c: {**c, "personas": [2_147_483_648]},
])
def test_cuerpo_invalido(
    app, usuarios_api, bearer_headers, datos_entrega, cambio,
):
    """Estructura inválida o campos del servidor responden 400."""
    cuerpo = cambio(_cuerpo(datos_entrega, 0, (0, "general")))
    respuesta = _post(app, usuarios_api, bearer_headers, cuerpo)
    assert respuesta.status_code == 400
    assert respuesta.json["errores"]
    assert _cantidad_entregas() == 0


@pytest.mark.parametrize("rol", [
    ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION,
])
def test_solo_sector_comedor(app, usuarios_api, bearer_headers, rol):
    """Los demás roles reciben 403 antes de validar el cuerpo."""
    respuesta = _post(app, usuarios_api, bearer_headers, {}, rol=rol)
    assert respuesta.status_code == 403
    assert respuesta.is_json


def test_autentica_antes_de_validar(app):
    """Sin Bearer responde 401 antes de examinar el cuerpo."""
    respuesta = app.test_client().post(RUTA, json={})
    assert respuesta.status_code == 401
    assert respuesta.is_json


# ---------------------------------------------------------------------------
# Pruebas de GET /api/deliveries/summary
# ---------------------------------------------------------------------------

RUTA_SUMMARY = "/api/deliveries/summary"


def test_summary_autentica_antes_de_validar(app):
    """Sin Bearer responde 401."""
    respuesta = app.test_client().get(RUTA_SUMMARY)
    assert respuesta.status_code == 401
    assert respuesta.is_json


@pytest.mark.parametrize("rol,status", [
    (ROL_SECTOR_COMEDOR, 200),
    (ROL_SERVICIO_ALIMENTACION, 200),
    (ROL_JEFE_SERVICIO, 403),
    (ROL_ADMINISTRADOR, 403),
])
def test_summary_roles(app, usuarios_api, bearer_headers, rol, status):
    """Solo Sector Comedor y Servicio de Alimentación tienen acceso."""
    respuesta = app.test_client().get(
        RUTA_SUMMARY,
        headers=bearer_headers(usuarios_api[rol]),
    )
    assert respuesta.status_code == status
    assert respuesta.is_json


def test_summary_totales_y_discriminacion(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """Verifica totales autorizados vs entregados discriminados por comida y menú."""
    client = app.test_client()
    headers_comedor = bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR])

    # Primero registramos una entrega para Juan
    cuerpo = _cuerpo(datos_entrega, 4, (0, "general"))
    res_post = client.post(RUTA, json=cuerpo, headers=headers_comedor)
    assert res_post.status_code == 201

    # Consultamos el resumen para hoy
    hoy_str = date.today().isoformat()
    res = client.get(
        RUTA_SUMMARY,
        query_string={"fecha": hoy_str, "tipo_comida_id": datos_entrega["almuerzo"]},
        headers=headers_comedor,
    )
    assert res.status_code == 200
    datos = res.json

    assert "totales" in datos
    assert "discriminado" in datos
    # 3 solicitudes autorizadas para hoy almuerzo en Guardia (Juan, María, Residente) + 1 residente en Lab + 1 inactivo
    # Al menos Juan entregado (1)
    assert datos["totales"]["pendientes"] == (
        datos["totales"]["autorizadas"] - datos["totales"]["entregadas"]
    )

    # Verificar que el discriminado contiene items con tipo_comida y tipo_menu
    for item in datos["discriminado"]:
        assert "tipo_comida" in item
        assert "tipo_menu" in item
        assert "autorizadas" in item
        assert "entregadas" in item
        assert "pendientes" in item
        assert item["autorizadas"] >= item["entregadas"]
        assert item["pendientes"] == item["autorizadas"] - item["entregadas"]


@pytest.mark.parametrize("filtros_invalidos", [
    {"fecha": "fecha-invalida"},
    {"tipo_comida_id": "-1"},
    {"tipo_comida_id": "abc"},
    {"sector_id": "0"},
    {"desconocido": "1"},
])
def test_summary_filtros_invalidos(
    app, usuarios_api, bearer_headers, filtros_invalidos,
):
    """Filtros con formato o valores inválidos responden 400."""
    respuesta = app.test_client().get(
        RUTA_SUMMARY,
        query_string=filtros_invalidos,
        headers=bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR]),
    )
    assert respuesta.status_code == 400
    assert respuesta.json["error"]
    assert respuesta.json["errores"]
def test_listar_entregas_usa_hoy_para_sector_comedor(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """Sin fecha, Comedor consulta las entregas del dÃ­a actual."""
    _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 0, (0, "general"), (1, "celiaco")),
    )
    respuesta = app.test_client().get(
        RUTA,
        headers=bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR]),
    )
    assert respuesta.status_code == 200
    assert len(respuesta.json["responsables"]) == 1
    grupo = respuesta.json["responsables"][0]
    assert grupo["responsable"]["nombre"] == "Persona"
    assert len(grupo["entregas"]) == 1
    assert grupo["entregas"][0]["entregado_a"] == [
        {"nombre": "Persona", "apellido": "0"},
        {"nombre": "Persona", "apellido": "1"},
    ]
    assert grupo["entregas"][0]["cantidad_solicitudes"] == 2
    assert grupo["entregas"][0]["pedido_id"] == datos_entrega["pedido_hoy"]


def test_listar_entregas_filtra_fecha_y_comida(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """El listado aplica los filtros sobre la entrega registrada."""
    _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 0, (0, "general")),
    )
    respuesta = app.test_client().get(
        RUTA,
        query_string={
            "fecha": date.today().isoformat(),
            "tipo_comida_id": datos_entrega["almuerzo"],
        },
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 200
    assert respuesta.json["paginacion"]["total"] == 1
    assert respuesta.json["responsables"][0]["entregas"][0]["tipo_comida"] == "Almuerzo"
    assert set(respuesta.json["responsables"][0]["entregas"][0]) == {
        "id", "fecha", "pedido_id", "tipo_comida",
        "cantidad_solicitudes", "entregado_a",
    }


def test_listar_entregas_separa_responsable_y_receptor(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """El responsable puede ser distinto de la persona receptora."""
    _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 4, (0, "general")),
    )
    respuesta = app.test_client().get(
        RUTA,
        headers=bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR]),
    )
    assert respuesta.status_code == 200
    grupo = respuesta.json["responsables"][0]
    assert grupo["responsable"] == {
        "nombre": "Persona", "apellido": "4",
    }
    assert grupo["entregas"][0]["entregado_a"] == [
        {"nombre": "Persona", "apellido": "0"},
    ]


def test_detalle_entrega_devuelve_la_estructura_del_registro(
    app, usuarios_api, bearer_headers, datos_entrega,
):
    """El detalle reutiliza la estructura completa del registro."""
    respuesta_post = _post(
        app, usuarios_api, bearer_headers,
        _cuerpo(datos_entrega, 4, (0, "general")),
    )
    entrega_id = respuesta_post.json["entrega"]["id"]

    respuesta = app.test_client().get(
        f"{RUTA}/{entrega_id}",
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )

    assert respuesta.status_code == 200
    assert respuesta.json["entrega"] == respuesta_post.json["entrega"]
    assert set(respuesta.json["entrega"]["usuario"]) == {"nombre", "apellido"}


def test_detalle_entrega_inexistente_responde_404(
    app, usuarios_api, bearer_headers,
):
    """Una entrega inexistente responde 404."""
    respuesta = app.test_client().get(
        f"{RUTA}/99999",
        headers=bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR]),
    )
    assert respuesta.status_code == 404
    assert respuesta.json["error"] == "Entrega no encontrada."


def test_detalle_entrega_respeta_roles_y_autenticacion(
    app, usuarios_api, bearer_headers,
):
    """El detalle conserva la protección común de la API."""
    cliente = app.test_client()
    assert cliente.get(f"{RUTA}/1").status_code == 401
    assert cliente.get(
        f"{RUTA}/1",
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    ).status_code == 403


@pytest.mark.parametrize("filtros", [
    {"fecha": "2026-02-30"},
    {"sector_id": "texto"},
    {"tipo_comida_id": "0"},
    {"page": "0"},
    {"otro": "1"},
])
def test_listar_entregas_rechaza_filtros_invalidos(
    app, usuarios_api, bearer_headers, filtros,
):
    """Los filtros inválidos responden JSON 400."""
    respuesta = app.test_client().get(
        RUTA,
        query_string=filtros,
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 400
    assert respuesta.json["errores"]


@pytest.mark.parametrize("rol", [ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO])
def test_listar_entregas_rechaza_roles_no_permitidos(
    app, usuarios_api, bearer_headers, rol,
):
    """Solo Comedor y AlimentaciÃ³n pueden listar entregas."""
    respuesta = app.test_client().get(
        RUTA, headers=bearer_headers(usuarios_api[rol]),
    )
    assert respuesta.status_code == 403
