"""Pruebas web de la configuración del mensaje de mantenimiento."""

import re

import pytest

from core.configuracion.queries import get_configuracion
from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)


def _sesion(client, rol=ROL_ADMINISTRADOR):
    """Simula una sesión iniciada con el rol indicado."""
    with client.session_transaction() as sesion:
        sesion["user"] = {
            "id": 1, "email": "usuario@example.com", "nombre": "Usuario",
            "apellido": "Prueba", "rol": rol,
        }


def _guardar(client, mensaje, modo=False, elementos="10"):
    """Envía el formulario de parámetros generales."""
    datos = {"elementos_por_pagina": elementos, "mensaje_mantenimiento": mensaje}
    if modo:
        datos["modo_mantenimiento"] = "1"
    return client.post("/settings", data=datos)


def _textarea(html):
    """Devuelve la etiqueta de apertura del textarea del mensaje."""
    return re.search(r'<textarea id="mensaje_mantenimiento"[^>]*>', html).group(0)


def test_administrador_guarda_el_mensaje(app):
    """Escenario 1: el mensaje modificado queda almacenado."""
    client = app.test_client()
    _sesion(client)

    respuesta = _guardar(client, "Volvemos a las 18 h.")

    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/settings")
    assert get_configuracion().mensaje_mantenimiento == "Volvemos a las 18 h."


def test_modificar_un_mensaje_existente(app):
    """Un segundo guardado reemplaza el mensaje anterior."""
    client = app.test_client()
    _sesion(client)
    _guardar(client, "Mensaje anterior")

    _guardar(client, "Mensaje nuevo")

    assert get_configuracion().mensaje_mantenimiento == "Mensaje nuevo"


def test_el_mensaje_guardado_se_muestra_en_el_formulario(app):
    """Después de guardar, el formulario muestra el mensaje almacenado."""
    client = app.test_client()
    _sesion(client)
    _guardar(client, "Sistema en mantenimiento")

    html = client.get("/settings").get_data(as_text=True)

    assert "Sistema en mantenimiento</textarea>" in html


def test_el_mensaje_se_guarda_sin_espacios_en_los_extremos(app):
    """Los espacios al principio y al final no se almacenan."""
    client = app.test_client()
    _sesion(client)

    _guardar(client, "   Volvemos pronto   ")

    assert get_configuracion().mensaje_mantenimiento == "Volvemos pronto"


def test_rechaza_mensaje_de_mas_de_255_caracteres(app):
    """El servidor rechaza mensajes que superan el máximo y no guarda nada."""
    client = app.test_client()
    _sesion(client)

    respuesta = _guardar(client, "x" * 256)

    assert respuesta.status_code == 400
    assert "no puede superar los 255 caracteres" in respuesta.get_data(as_text=True)
    assert get_configuracion() is None


def test_rechaza_mensaje_vacio_con_mantenimiento_activo(app):
    """Con el modo mantenimiento activo el mensaje es obligatorio."""
    client = app.test_client()
    _sesion(client)

    respuesta = _guardar(client, "   ", modo=True)

    assert respuesta.status_code == 400
    assert "El mensaje es obligatorio" in respuesta.get_data(as_text=True)
    assert get_configuracion() is None


@pytest.mark.parametrize("rol", [ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR])
def test_solo_el_administrador_puede_configurar_el_mensaje(app, rol):
    """Otros roles reciben 403 y el mensaje no se guarda."""
    client = app.test_client()
    _sesion(client, rol)

    respuesta = _guardar(client, "Mensaje no autorizado")

    assert respuesta.status_code == 403
    assert get_configuracion() is None


def test_formulario_valida_en_cliente_el_mensaje_obligatorio(app):
    """El textarea es obligatorio en el HTML solo si el mantenimiento está activo."""
    client = app.test_client()
    _sesion(client)

    html = client.get("/settings").get_data(as_text=True)
    assert "required" not in _textarea(html)
    assert 'getElementById("modo_mantenimiento")' in html

    _guardar(client, "Mantenimiento programado", modo=True)
    html = client.get("/settings").get_data(as_text=True)
    assert "required" in _textarea(html)
