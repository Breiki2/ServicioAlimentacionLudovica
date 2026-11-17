"""Regresiones de la separación HTML/JSON y seguridad de la API con Bearer."""

from datetime import datetime, timedelta, timezone
import re
import uuid

import jwt
import pytest

from core.auth.services import verificar_token_api
from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models import (
    Personal,
    Rol,
    Sector,
    TipoMenu,
    TipoPersonal,
    User,
    jefes_sector,
)
from core.models.token_revocado import TokenRevocado


@pytest.fixture
def datos_api(app, usuarios_api):
    """Crea sectores y fichas para verificar visibilidad y permisos por rol."""
    propio = Sector(nombre="Pediatría", descripcion="Propio", activo=True)
    ajeno = Sector(nombre="Laboratorio", descripcion="Otro", activo=True)
    inactivo = Sector(nombre="Archivo", descripcion="Histórico", activo=False)
    fijo = TipoPersonal(nombre="Personal Fijo")
    residente = TipoPersonal(nombre="Residente")
    menu = TipoMenu(nombre="General")
    personas = [
        Personal(
            dni=30000001,
            nombre="Ana",
            apellido="Gómez",
            estado=True,
            sector=propio,
            tipo_personal=fijo,
            tipo_menu=menu,
        ),
        Personal(
            dni=30000002,
            nombre="Luis",
            apellido="Ruiz",
            estado=True,
            sector=ajeno,
            tipo_personal=fijo,
            tipo_menu=menu,
        ),
        Personal(
            dni=30000003,
            nombre="Julia",
            apellido="Díaz",
            estado=True,
            tipo_personal=residente,
            tipo_menu=menu,
        ),
    ]
    db.session.add_all(
        [propio, ajeno, inactivo, fijo, residente, menu, *personas]
    )
    db.session.flush()
    db.session.execute(
        jefes_sector.insert().values(
            usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
            sector_id=propio.id,
        )
    )
    db.session.commit()
    return {
        "propio": propio.id,
        "ajeno": ajeno.id,
        "inactivo": inactivo.id,
        "fijo": fijo.id,
        "residente": residente.id,
        "menu": menu.id,
        "personas": [p.id for p in personas],
    }


def _rutas_api(app):
    """Enumera las operaciones reales para que las nuevas rutas también se prueben."""
    for regla in app.url_map.iter_rules():
        if (
            not regla.rule.startswith("/api/")
            or regla.endpoint
            in ("api.api_auth.login", "api.api_auth.login_google", "api.api_configuracion.show")
        ):
            continue
        ruta = re.sub(r"<int:[^>]+>", "999", regla.rule)
        for metodo in sorted(regla.methods - {"HEAD", "OPTIONS"}):
            yield ruta, metodo


def test_toda_la_api_exige_bearer_antes_de_procesar_datos(app):
    """Las operaciones privadas rechazan JSON inválido antes de procesarlo."""
    client = app.test_client()
    for ruta, metodo in _rutas_api(app):
        respuesta = client.open(ruta, method=metodo, json=[])
        assert respuesta.status_code == 401, (metodo, ruta)
        assert respuesta.is_json
        assert "Location" not in respuesta.headers


def test_configuracion_es_publica(app):
    """La excepción pública de Etapa 2 expone solo parámetros del sistema."""
    respuesta = app.test_client().get("/api/configuration")
    assert respuesta.status_code == 200
    assert set(respuesta.json) == {
        "elementos_por_pagina", "modo_mantenimiento", "mensaje_mantenimiento",
        "hora_corte_pedidos", "horarios_comida",
    }


def test_cookie_administrativa_no_autentica_la_api(app):
    """Una sesión válida para Jinja no habilita ninguna operación JSON."""
    client = app.test_client()
    with client.session_transaction() as sesion:
        sesion["user"] = {"id": 1, "rol": ROL_ADMINISTRADOR}
    for ruta, metodo in _rutas_api(app):
        respuesta = client.open(ruta, method=metodo, json={})
        assert respuesta.status_code == 401, (metodo, ruta)
        assert respuesta.is_json


@pytest.mark.parametrize(
    "datos",
    [
        None,
        [],
        "texto",
        1,
        {},
        {"email": 1, "password": "clave"},
        {"email": "api@example.com", "password": []},
        {"email": "api@example.com", "password": "x" * 73},
    ],
)
def test_login_rechaza_cuerpos_invalidos_sin_excepciones(app, datos):
    """El login público valida estructura y tipos antes de consultar credenciales."""
    respuesta = app.test_client().post("/api/auth/login", json=datos)
    assert respuesta.status_code == 400
    assert respuesta.is_json


@pytest.mark.parametrize(
    "rol", [ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR]
)
def test_login_operativo_permite_usar_token_sin_cookie(app, usuarios_api, rol):
    """El token del login sirve para el resto de la API sin sesión HTML."""
    usuario = db.session.get(User, usuarios_api[rol])
    client = app.test_client(use_cookies=False)
    respuesta = client.post(
        "/api/auth/login",
        json={
            "email": usuario.email,
            "password": "prueba1234",
        },
    )
    assert respuesta.status_code == 200
    headers = {"Authorization": f"Bearer {respuesta.json['token']}"}
    for ruta in (
        "/api/auth/me",
        "/api/configuration",
        "/api/personnel",
        "/api/menu-types",
        "/api/personnel-types",
    ):
        respuesta = client.get(ruta, headers=headers)
        assert respuesta.status_code == 200, ruta
        assert respuesta.is_json


def test_admin_solo_inicia_sesion_por_html(app, usuarios_api):
    """El admin obtiene sesión desde HTML y recibe 403 en el login operativo."""
    usuario = db.session.get(User, usuarios_api[ROL_ADMINISTRADOR])
    client = app.test_client()
    datos = {"email": usuario.email, "password": "prueba1234"}
    assert client.post("/api/auth/login", json=datos).status_code == 403
    assert client.post("/auth/login", data=datos).status_code == 302
    for ruta in (
        "/",
        "/users",
        "/settings",
        "/sectors",
        "/sectors/new",
        "/staff",
    ):
        respuesta = client.get(ruta)
        assert respuesta.status_code == 200
        assert respuesta.mimetype == "text/html"
    assert client.get("/api/configuration").status_code == 200


@pytest.mark.parametrize(
    "cabecera", ["", "Bearer", "Basic abc", "Bearer basura", "Bearer a b"]
)
def test_cabecera_invalida_responde_401(app, cabecera):
    """El parser no acepta credenciales incompletas ni esquemas alternativos."""
    respuesta = app.test_client().get(
        "/api/auth/me", headers={"Authorization": cabecera}
    )
    assert respuesta.status_code == 401
    assert respuesta.is_json


@pytest.mark.parametrize(
    "cambio",
    [
        {"exp": 1},
        {"exp": None},
        {"sub": "incorrecto"},
        {"sub": "9" * 100},
        {"sub": "0"},
        {"jti": None},
        {"iat": "no es fecha"},
    ],
)
def test_claims_invalidos_no_producen_500(app, usuarios_api, cambio):
    """La firma válida no convierte un payload malformado en una identidad válida."""
    ahora = datetime.now(timezone.utc)
    payload = {
        "sub": str(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
        "jti": str(uuid.uuid4()),
        "iat": ahora,
        "exp": ahora + timedelta(hours=1),
    }
    payload.update(cambio)
    token = jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")
    respuesta = app.test_client().get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert respuesta.status_code == 401
    assert respuesta.is_json


def test_token_sin_expiracion_es_rechazado(app, usuarios_api):
    """La API exige una expiración aunque el JWT tenga una firma válida."""
    token = jwt.encode(
        {"sub": str(usuarios_api[ROL_SERVICIO_ALIMENTACION])},
        app.config["SECRET_KEY"],
        algorithm="HS256",
    )
    assert (
        app.test_client()
        .get(
            "/api/auth/me",
            headers={
                "Authorization": f"Bearer {token}",
            },
        )
        .status_code
        == 401
    )


def test_token_con_firma_ajena_es_rechazado(app, usuarios_api):
    """Un JWT estructuralmente válido no autentica si se firma con otra clave."""
    ahora = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": str(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
            "jti": str(uuid.uuid4()),
            "iat": ahora,
            "exp": ahora + timedelta(hours=1),
        },
        "una-clave-distinta-y-suficientemente-larga",
        algorithm="HS256",
    )
    respuesta = app.test_client().get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )
    assert respuesta.status_code == 401
    assert respuesta.is_json


def test_catalogos_devuelven_datos_completos(
    app, usuarios_api, datos_api, bearer_headers
):
    """Todos los tipos predefinidos se exponen por JSON sin paginación."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR])
    assert client.get("/api/menu-types", headers=headers).json == [
        {"id": datos_api["menu"], "nombre": "General"},
    ]
    tipos = client.get("/api/personnel-types", headers=headers).json
    assert {tipo["nombre"] for tipo in tipos} == {"Personal Fijo", "Residente"}


def test_logout_revoca_token_en_base(app, usuarios_api, bearer_headers):
    """Cerrar sesión deja una revocación persistida y el token pierde vigencia."""
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    token = headers["Authorization"].split()[1]
    client = app.test_client()
    assert client.post("/api/auth/logout", headers=headers).status_code == 200
    payload = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
    assert db.session.get(TokenRevocado, payload["jti"]) is not None
    db.session.expire_all()
    assert verificar_token_api(token, app.config["SECRET_KEY"]) is None
    assert client.get("/api/auth/me", headers=headers).status_code == 401


@pytest.mark.parametrize("estado", ["bloqueado", "eliminado"])
def test_token_no_habilita_usuario_retirado(
    app, usuarios_api, bearer_headers, estado
):
    """La identidad se revalida contra la base en cada petición."""
    usuario = db.session.get(User, usuarios_api[ROL_SERVICIO_ALIMENTACION])
    headers = bearer_headers(usuario.id)
    client = app.test_client()
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    if estado == "bloqueado":
        usuario.activo = False
    else:
        usuario.delete()
    db.session.commit()
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt(
    app, usuarios_api, bearer_headers
):
    """El rol firmado anterior no permite seguir modificando personal."""
    usuario = db.session.get(User, usuarios_api[ROL_SERVICIO_ALIMENTACION])
    headers = bearer_headers(usuario.id)
    client = app.test_client()
    assert (
        client.post("/api/personnel", json={}, headers=headers).status_code
        == 400
    )
    usuario.rol = db.session.get(User, usuarios_api[ROL_SECTOR_COMEDOR]).rol
    db.session.commit()
    assert (
        client.post("/api/personnel", json={}, headers=headers).status_code
        == 403
    )
    usuario.rol = db.session.get(User, usuarios_api[ROL_ADMINISTRADOR]).rol
    db.session.commit()
    assert client.get("/api/auth/me", headers=headers).status_code == 403


def test_sesion_adulterada_no_cambia_identidad_del_token(
    app, usuarios_api, bearer_headers
):
    """Los datos de la cookie no elevan los permisos de un token de Comedor."""
    client = app.test_client()
    with client.session_transaction() as sesion:
        sesion["user"] = {
            "id": usuarios_api[ROL_ADMINISTRADOR],
            "rol": ROL_ADMINISTRADOR,
        }
    headers = bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR])
    respuesta = client.get("/api/auth/me", headers=headers)
    assert respuesta.json["id"] == usuarios_api[ROL_SECTOR_COMEDOR]
    assert (
        client.delete("/api/personnel/999", headers=headers).status_code == 403
    )
    assert client.get("/api/auth/me").status_code == 401


def test_me_incluye_sector_del_jefe(
    app, usuarios_api, datos_api, bearer_headers
):
    """Vue recibe el sector de la asociación persistida, no de la sesión."""
    respuesta = app.test_client().get(
        "/api/auth/me", headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    )
    assert respuesta.json["sector_id"] == datos_api["propio"]
    assert respuesta.json["sector"]["nombre"] == "Pediatría"


def test_api_sectores_es_json_y_conserva_inactivos(
    app, usuarios_api, datos_api, bearer_headers
):
    """Por defecto se listan activos y el detalle permite consultar históricos."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    respuesta = client.get("/api/sectors", headers=headers)
    assert respuesta.is_json
    assert {s["id"] for s in respuesta.json["sectores"]} == {
        datos_api["propio"],
        datos_api["ajeno"],
    }
    respuesta = client.get("/api/sectors?estado=todos", headers=headers)
    assert len(respuesta.json["sectores"]) == 3
    assert (
        client.get(
            f"/api/sectors/{datos_api['inactivo']}", headers=headers
        ).json["activo"]
        is False
    )
    assert client.get("/api/sectors/999", headers=headers).status_code == 404
    assert (
        client.get(
            "/api/sectors?estado=incorrecto", headers=headers
        ).status_code
        == 400
    )


def test_jefe_no_puede_consultar_catalogo_de_sectores(
    app, usuarios_api, bearer_headers
):
    """El rol se comprueba antes de buscar sectores o validar filtros."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    for ruta in (
        "/api/sectors",
        "/api/sectors/999",
        "/api/sectors?estado=incorrecto",
    ):
        assert client.get(ruta, headers=headers).status_code == 403


def test_personal_del_jefe_se_limita_en_backend(
    app, usuarios_api, datos_api, bearer_headers
):
    """Un sector enviado por el cliente no expone personal ajeno."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    respuesta = client.get(
        f"/api/personnel?sector_id={datos_api['ajeno']}", headers=headers
    )
    assert {p["id"] for p in respuesta.json["personnel"]} == {
        datos_api["personas"][0],
        datos_api["personas"][2],
    }
    assert (
        client.get(
            f"/api/personnel/{datos_api['personas'][1]}", headers=headers
        ).status_code
        == 403
    )
    assert (
        client.get(
            f"/api/personnel/{datos_api['personas'][2]}", headers=headers
        ).status_code
        == 200
    )
    assert (
        client.get(
            f"/api/sectors/{datos_api['ajeno']}/personnel", headers=headers
        ).status_code
        == 403
    )
    respuesta = client.get(
        f"/api/sectors/{datos_api['propio']}/personnel", headers=headers
    )
    assert [p["id"] for p in respuesta.json["personnel"]] == [
        datos_api["personas"][0]
    ]


@pytest.mark.parametrize(
    "query",
    [
        "page=0",
        "orden=incorrecto",
        "direccion=no",
        "estado=no",
        "sector_id=no",
        "tipo_personal_id=-1",
        "dni=abc",
    ],
)
def test_personal_rechaza_filtros_invalidos(
    app, usuarios_api, bearer_headers, query
):
    """Los filtros inválidos reciben 400 JSON en lugar de valores por defecto."""
    respuesta = app.test_client().get(
        f"/api/personnel?{query}",
        headers=bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR]),
    )
    assert respuesta.status_code == 400
    assert respuesta.is_json


def test_jefe_crea_en_su_sector_y_no_crea_residentes(
    app, usuarios_api, datos_api, bearer_headers
):
    """El sector se toma de la asociación del Jefe, aun si el cliente manda otro."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    datos = {
        "dni": "30999999",
        "nombre": "Eva",
        "apellido": "Ruiz",
        "tipo_personal_id": datos_api["fijo"],
        "tipo_menu_id": datos_api["menu"],
        "sector_id": datos_api["ajeno"],
    }
    respuesta = client.post("/api/personnel", json=datos, headers=headers)
    assert respuesta.status_code == 201
    assert respuesta.json["personal"]["sector"]["id"] == datos_api["propio"]
    assert respuesta.json["personal"]["activo"] is True
    assert (
        client.post("/api/personnel", json=datos, headers=headers).status_code
        == 409
    )
    datos.update(dni="30999998", tipo_personal_id=datos_api["residente"])
    assert (
        client.post("/api/personnel", json=datos, headers=headers).status_code
        == 403
    )


def test_alimentacion_crea_residente_y_comedor_no_modifica(
    app, usuarios_api, datos_api, bearer_headers
):
    """Alimentación puede gestionar residentes; Comedor solamente consulta."""
    client = app.test_client()
    datos = {
        "dni": "30999999",
        "nombre": "Eva",
        "apellido": "Ruiz",
        "tipo_personal_id": datos_api["residente"],
        "tipo_menu_id": datos_api["menu"],
        "sector_id": datos_api["ajeno"],
    }
    respuesta = client.post(
        "/api/personnel",
        json=datos,
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 201
    assert respuesta.json["personal"]["sector"] is None
    headers = bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR])
    for metodo, ruta in (
        ("POST", "/api/personnel"),
        ("PUT", "/api/personnel/999"),
        ("DELETE", "/api/personnel/999"),
    ):
        assert (
            client.open(
                ruta, method=metodo, json=[], headers=headers
            ).status_code
            == 403
        )


def test_api_siempre_responde_json_y_no_expone_formularios(
    app, usuarios_api, datos_api, bearer_headers
):
    """Las rutas antiguas son 404 JSON y los métodos inválidos son 405 JSON."""
    client = app.test_client()
    for ruta, metodo in _rutas_api(app):
        headers = bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR])
        respuesta = client.open(ruta, method=metodo, json={}, headers=headers)
        assert respuesta.is_json, (metodo, ruta, respuesta.status_code)
        assert "Location" not in respuesta.headers
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    for ruta in (
        "/api/sectors/list",
        "/api/sectors/new",
        "/api/sectors/1/edit",
        "/api/users",
    ):
        respuesta = client.get(ruta, headers=headers)
        assert respuesta.status_code == 404
        assert respuesta.is_json
    respuesta = client.post("/api/sectors", json={}, headers=headers)
    assert respuesta.status_code == 405
    assert respuesta.is_json
    assert "GET" in respuesta.headers["Allow"]


def test_paginacion_configurada_se_aplica_a_consultas_api(
    app, usuarios_api, datos_api, bearer_headers
):
    """Sectores y personal respetan el valor guardado desde configuración."""
    from core.configuracion.services import actualizar_configuracion

    actualizar_configuracion(1, False, "")
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    assert (
        len(client.get("/api/sectors", headers=headers).json["sectores"]) == 1
    )
    assert (
        len(client.get("/api/personnel", headers=headers).json["personnel"])
        == 1
    )


def test_preflight_cors_no_ejecuta_operacion_ni_exige_token(app):
    """Vue puede negociar la cabecera Authorization antes de autenticarse."""
    respuesta = app.test_client().options(
        "/api/personnel",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Authorization",
        },
    )
    assert respuesta.status_code == 200
    assert (
        respuesta.headers["Access-Control-Allow-Origin"]
        == "http://localhost:5173"
    )


def test_logout_sigue_revocado_en_otra_instancia(tmp_path, monkeypatch):
    """Dos aplicaciones comparten la revocación por base, no por memoria local."""
    from core.auth.services import generar_token_api, hash_password
    from web import create_app
    from web.config import TestingConfig

    archivo = tmp_path / "revocaciones.sqlite"
    monkeypatch.setattr(
        TestingConfig,
        "SQLALCHEMY_ENGINES",
        {
            "default": f"sqlite:///{archivo.as_posix()}",
        },
    )
    primera = create_app("testing")
    with primera.app_context():
        usuario = User(
            dni=31000000,
            email="persistente@example.com",
            nombre="Ana",
            apellido="Ruiz",
            password_hash=hash_password("prueba1234"),
            activo=True,
            rol=Rol(nombre=ROL_SERVICIO_ALIMENTACION),
        )
        db.session.add(usuario)
        db.session.commit()
        token = generar_token_api(usuario, primera.config["SECRET_KEY"])
        headers = {"Authorization": f"Bearer {token}"}
        assert (
            primera.test_client()
            .post("/api/auth/logout", headers=headers)
            .status_code
            == 200
        )
    segunda = create_app("testing")
    respuesta = segunda.test_client().get("/api/auth/me", headers=headers)
    assert respuesta.status_code == 401
    assert respuesta.is_json


@pytest.mark.parametrize(
    "metodo,ruta",
    [
        ("GET", "/api/personnel/2147483648"),
        ("PUT", "/api/personnel/2147483648"),
        ("DELETE", "/api/personnel/2147483648"),
        ("GET", "/api/sectors/2147483648"),
        ("GET", "/api/sectors/2147483648/personnel"),
    ],
)
def test_id_fuera_de_rango_no_llega_a_base(
    app, usuarios_api, bearer_headers, metodo, ruta
):
    """Los identificadores demasiado grandes no producen errores de base."""
    respuesta = app.test_client().open(
        ruta,
        method=metodo,
        json={},
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 400
    assert respuesta.is_json


def test_error_http_no_previsto_tambien_es_json(
    app, usuarios_api, bearer_headers
):
    """Un cuerpo demasiado grande recibe 413 JSON después de autenticar."""
    app.config["MAX_CONTENT_LENGTH"] = 20
    respuesta = app.test_client().post(
        "/api/personnel",
        json={"nombre": "x" * 100},
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 413
    assert respuesta.is_json


def test_produccion_requiere_secreto_de_entorno(monkeypatch):
    """Se rechaza una firma débil antes de inicializar sesiones o base."""
    from web import create_app
    from web.config import ProductionConfig

    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "corta")
    with pytest.raises(ValueError, match="SECRET_KEY"):
        create_app("production")


def test_jefe_no_modifica_ajenos_residentes_ni_traslada(
    app, usuarios_api, datos_api, bearer_headers
):
    """Los permisos de edición no dependen de lo que se muestre en el front."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    for persona_id in datos_api["personas"][1:]:
        assert (
            client.put(
                f"/api/personnel/{persona_id}", json={}, headers=headers
            ).status_code
            == 403
        )
    datos = {
        "dni": 30000001,
        "nombre": "Ana",
        "apellido": "Ruiz",
        "estado": True,
        "tipo_personal_id": datos_api["fijo"],
        "tipo_menu_id": datos_api["menu"],
        "sector_id": datos_api["ajeno"],
    }
    assert (
        client.put(
            f"/api/personnel/{datos_api['personas'][0]}",
            json=datos,
            headers=headers,
        ).status_code
        == 403
    )


def test_mantenimiento_exige_token_antes_del_bloqueo(
    app, usuarios_api, bearer_headers
):
    """Sin Bearer sigue siendo 401; con Bearer operativo se recibe 503 JSON."""
    from core.configuracion.services import actualizar_configuracion

    actualizar_configuracion(10, True, "Volvemos pronto.")
    client = app.test_client()
    assert client.post("/api/personnel", json=[]).status_code == 401
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    respuesta = client.post("/api/personnel", json=[], headers=headers)
    assert respuesta.status_code == 503
    assert respuesta.json["mensaje"] == "Volvemos pronto."
    assert client.get("/api/configuration", headers=headers).status_code == 200
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    assert client.post("/api/auth/logout", headers=headers).status_code == 200


def test_login_google_valida_token_y_reglas_de_acceso(
    app, usuarios_api, monkeypatch
):
    """Verifica CRI-09 y CRI-10 en POST /api/auth/google."""
    from core.auth import services as auth_services

    client_id = "test-client-id.apps.googleusercontent.com"
    app.config["GOOGLE_CLIENT_ID"] = client_id
    jefe = db.session.get(User, usuarios_api[ROL_JEFE_SERVICIO])
    admin = db.session.get(User, usuarios_api[ROL_ADMINISTRADOR])

    tokens_simulados = {
        "tok-jefe": {
            "iss": "https://accounts.google.com",
            "aud": client_id,
            "sub": "google-sub-123",
            "email": jefe.email,
            "email_verified": True,
        },
        "tok-iss-invalido": {
            "iss": "https://evil.example.com",
            "aud": client_id,
            "sub": "google-sub-123",
            "email": jefe.email,
            "email_verified": True,
        },
        "tok-email-no-verificado": {
            "iss": "https://accounts.google.com",
            "aud": client_id,
            "sub": "google-sub-123",
            "email": jefe.email,
            "email_verified": False,
        },
        "tok-no-registrado": {
            "iss": "https://accounts.google.com",
            "aud": client_id,
            "sub": "google-sub-999",
            "email": "nuevo.no.registrado@hospital.gob.ar",
            "email_verified": True,
        },
        "tok-admin": {
            "iss": "https://accounts.google.com",
            "aud": client_id,
            "sub": "google-sub-admin",
            "email": admin.email,
            "email_verified": True,
        },
    }

    def _verificar_falso(id_token, _request, audience):
        if audience != client_id or id_token not in tokens_simulados:
            raise ValueError("Token inválido o expirado.")
        return tokens_simulados[id_token]

    monkeypatch.setattr(
        auth_services.google_id_token, "verify_oauth2_token", _verificar_falso
    )

    client = app.test_client(use_cookies=False)

    # 1. Cuerpos inválidos -> 400
    for invalido in (None, [], {}, {"credential": ""}, {"credential": 123}):
        assert client.post("/api/auth/google", json=invalido).status_code == 400

    # 2. Login exitoso ignora cualquier email enviado por el cliente en el body
    resp = client.post(
        "/api/auth/google",
        json={"credential": "tok-jefe", "email": "otro@hospital.gob.ar"},
    )
    assert resp.status_code == 200
    assert resp.json["user"]["email"] == jefe.email
    me_resp = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {resp.json['token']}"},
    )
    assert me_resp.status_code == 200

    # 3. Firma/vencimiento/audiencia, emisor o email no verificado -> 401
    for cred in (
        "tok-inexistente-o-expirado",
        "tok-iss-invalido",
        "tok-email-no-verificado",
    ):
        assert (
            client.post(
                "/api/auth/google", json={"credential": cred}
            ).status_code
            == 401
        )

    # 4. Usuario no registrado -> 403 y no lo crea en la base de datos
    assert (
        client.post(
            "/api/auth/google", json={"credential": "tok-no-registrado"}
        ).status_code
        == 403
    )
    assert (
        db.session.query(User)
        .filter_by(email="nuevo.no.registrado@hospital.gob.ar")
        .first()
        is None
    )

    # 5. Administrador -> 403
    assert (
        client.post(
            "/api/auth/google", json={"credential": "tok-admin"}
        ).status_code
        == 403
    )

    # 6. Usuario bloqueado -> 403
    jefe.activo = False
    db.session.commit()
    assert (
        client.post(
            "/api/auth/google", json={"credential": "tok-jefe"}
        ).status_code
        == 403
    )
