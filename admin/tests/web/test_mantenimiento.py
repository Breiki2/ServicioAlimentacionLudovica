"""Pruebas de la activación y desactivación del modo mantenimiento."""

import pytest
from flask import jsonify

from core.configuracion import services
from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from web.mantenimiento import MSG_SISTEMA_EN_MANTENIMIENTO, es_ruta_bloqueable
from web.api_decorators import ROLES_OPERATIVOS, roles_required

RUTA_PRUEBA = "/api/_prueba"
MENSAJE = "Volvemos a las 18 h."


@pytest.fixture
def client(app, usuarios_api, bearer_headers):
    """Cliente con un endpoint de API de prueba que exige Bearer, como los reales.

    El endpoint solo existe en los tests: así el hook se prueba sin depender
    de qué blueprints de la API estén registrados.
    """

    @roles_required(*ROLES_OPERATIVOS)
    def endpoint_de_prueba():
        """Permite comprobar el hook con una operación autenticada."""
        return jsonify({"ok": True}), 200

    app.add_url_rule(RUTA_PRUEBA, "endpoint_de_prueba", endpoint_de_prueba)
    cliente = app.test_client()
    cliente.api_headers = lambda rol: bearer_headers(usuarios_api[rol])
    return cliente


def _sesion(client, rol):
    """Envía Bearer a la API y una sesión separada para el panel HTML."""
    client.environ_base["HTTP_AUTHORIZATION"] = client.api_headers(rol)[
        "Authorization"
    ]
    with client.session_transaction() as sesion:
        sesion["user"] = {
            "id": 1,
            "email": "usuario@example.com",
            "nombre": "Usuario",
            "apellido": "Prueba",
            "rol": rol,
        }


def _guardar_desde_settings(client, modo, mensaje=MENSAJE):
    """El Administrador guarda los parámetros generales desde la pantalla."""
    _sesion(client, ROL_ADMINISTRADOR)
    datos = {"elementos_por_pagina": "10", "mensaje_mantenimiento": mensaje}
    if modo:
        datos["modo_mantenimiento"] = "1"
    return client.post("/settings", data=datos)


def _activar():
    """Deja el modo mantenimiento activo con un mensaje configurado."""
    services.actualizar_configuracion(10, True, MENSAJE)


@pytest.mark.parametrize(
    "ruta, usuario, esperado",
    [
        (RUTA_PRUEBA, {"rol": ROL_JEFE_SERVICIO}, True),
        ("/api", {"rol": ROL_SECTOR_COMEDOR}, True),
        (RUTA_PRUEBA, {"rol": ROL_ADMINISTRADOR}, False),
        (RUTA_PRUEBA, None, False),
        ("/api/configuration", {"rol": ROL_JEFE_SERVICIO}, False),
        ("/api/configuration/", {"rol": ROL_JEFE_SERVICIO}, False),
        ("/api/auth/logout", {"rol": ROL_JEFE_SERVICIO}, False),
        ("/settings", {"rol": ROL_JEFE_SERVICIO}, False),
        ("/apiarios", {"rol": ROL_JEFE_SERVICIO}, False),
    ],
)
def test_rutas_bloqueables(ruta, usuario, esperado):
    """Solo se bloquea la API para usuarios autenticados que no son Administradores."""
    assert es_ruta_bloqueable(ruta, usuario) is esperado


def test_activar_bloquea_la_api_con_el_mensaje(app, client):
    """Escenario 1: se guarda el estado y la API muestra el mensaje configurado."""
    respuesta = _guardar_desde_settings(client, modo=True)
    assert respuesta.status_code == 302
    assert services.estado_mantenimiento() == (True, MENSAJE)

    _sesion(client, ROL_JEFE_SERVICIO)
    respuesta = client.get(RUTA_PRUEBA)

    assert respuesta.status_code == 503
    assert respuesta.get_json() == {
        "error": MSG_SISTEMA_EN_MANTENIMIENTO,
        "mensaje": MENSAJE,
    }


@pytest.mark.parametrize(
    "rol", [ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR]
)
def test_mantenimiento_bloquea_a_los_roles_operativos(app, client, rol):
    """Todos los roles que no son Administrador reciben el mensaje de mantenimiento."""
    _activar()
    _sesion(client, rol)

    assert client.get(RUTA_PRUEBA).status_code == 503


def test_el_administrador_sigue_operando_en_mantenimiento(app, client):
    """El Administrador no se bloquea, para poder desactivar el modo."""
    _activar()
    _sesion(client, ROL_ADMINISTRADOR)

    assert client.get(RUTA_PRUEBA).status_code == 403
    assert client.get("/settings").status_code == 200


def test_sin_sesion_responde_401_antes_que_mantenimiento(app, client):
    """La autenticación se evalúa antes que el modo mantenimiento."""
    _activar()

    assert client.get(RUTA_PRUEBA).status_code == 401


def test_activar_sin_mensaje_muestra_error_y_no_bloquea(app, client):
    """Escenario 2: sin mensaje no se activa el modo y la API sigue disponible."""
    respuesta = _guardar_desde_settings(client, modo=True, mensaje="")

    assert respuesta.status_code == 400
    assert "El mensaje es obligatorio" in respuesta.get_data(as_text=True)
    assert services.estado_mantenimiento()[0] is False

    _sesion(client, ROL_JEFE_SERVICIO)
    assert client.get(RUTA_PRUEBA).status_code == 200


def test_desactivar_restablece_el_funcionamiento(app, client):
    """Escenario 3: al desactivar el modo, la API vuelve a responder normalmente."""
    _guardar_desde_settings(client, modo=True)
    _sesion(client, ROL_JEFE_SERVICIO)
    assert client.get(RUTA_PRUEBA).status_code == 503

    respuesta = _guardar_desde_settings(client, modo=False)
    assert respuesta.status_code == 302
    assert services.estado_mantenimiento() == (False, MENSAJE)

    _sesion(client, ROL_JEFE_SERVICIO)
    assert client.get(RUTA_PRUEBA).status_code == 200


def test_sin_configuracion_guardada_no_hay_mantenimiento(app, client):
    """Si todavía no existe la configuración, el sistema funciona normalmente."""
    _sesion(client, ROL_JEFE_SERVICIO)

    assert client.get(RUTA_PRUEBA).status_code == 200


def test_settings_avisa_cuando_el_mantenimiento_esta_activo(app, client):
    """La pantalla de parámetros muestra el aviso solo con el modo activo."""
    _guardar_desde_settings(client, modo=False)
    assert "Modo mantenimiento activo" not in client.get("/settings").get_data(
        as_text=True
    )

    _guardar_desde_settings(client, modo=True)
    html = client.get("/settings").get_data(as_text=True)
    assert "Modo mantenimiento activo" in html
    assert f"«{MENSAJE}»" in html
