"""Tests de la API JSON de configuracion."""


def test_api_configuracion_requiere_token(app):
    """Responde 401 si no hay usuario autenticado."""
    client = app.test_client()

    response = client.get("/api/configuration")

    assert response.status_code == 401
    assert response.get_json()["error"] == "No autenticado."


def test_api_configuracion_devuelve_defaults_con_token(
    app, usuarios_api, bearer_headers
):
    """Devuelve la configuracion general para usuarios autenticados."""
    client = app.test_client()
    response = client.get(
        "/api/configuration",
        headers=bearer_headers(usuarios_api["Servicio de Alimentación"]),
    )

    assert response.status_code == 200
    assert response.get_json() == {
        "elementos_por_pagina": 10,
        "modo_mantenimiento": False,
        "mensaje_mantenimiento": "",
    }
