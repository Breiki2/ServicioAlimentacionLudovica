"""Tests del controller HTML de configuracion."""


def test_settings_requiere_administrador(app):
    """La pantalla privada de configuracion requiere sesion."""
    client = app.test_client()

    response = client.get("/settings")

    assert response.status_code in (302, 401)


def test_settings_renderiza_formulario_para_administrador(app):
    """La pantalla de configuracion se expone en la ruta HTML esperada."""
    client = app.test_client()
    with client.session_transaction() as session:
        session["user"] = {
            "id": 1,
            "email": "admin@example.com",
            "nombre": "Admin",
            "apellido": "Demo",
            "rol": "Administrador",
        }

    response = client.get("/settings")

    assert response.status_code == 200
    assert b'name="elementos_por_pagina"' in response.data
    assert b'name="modo_mantenimiento"' in response.data
    assert b'name="mensaje_mantenimiento"' in response.data
