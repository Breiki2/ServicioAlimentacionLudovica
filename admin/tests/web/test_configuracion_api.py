"""Tests de la API JSON de configuracion."""


def test_api_configuracion_requiere_sesion(app):
    """Responde 401 si no hay usuario autenticado."""
    client = app.test_client()

    response = client.get("/api/configuration")

    assert response.status_code == 401
    assert response.get_json()["error"] == "No autenticado."


def test_api_configuracion_devuelve_defaults_con_sesion(app):
    """Devuelve la configuracion general para usuarios autenticados."""
    client = app.test_client()
    with client.session_transaction() as session:
        session["user"] = {
            "id": 1,
            "email": "admin@example.com",
            "nombre": "Admin",
            "apellido": "Demo",
            "rol": "Administrador",
        }

    response = client.get("/api/configuration")

    assert response.status_code == 200
    assert response.get_json() == {
        "elementos_por_pagina": 10,
        "modo_mantenimiento": False,
        "mensaje_mantenimiento": "",
    }
