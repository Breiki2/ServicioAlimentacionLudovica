"""Tests de la API JSON de configuracion."""


def test_api_configuracion_es_publica(app):
    """La aplicacion puede consultar configuracion antes del login."""
    client = app.test_client()

    response = client.get("/api/configuration")

    assert response.status_code == 200
    assert response.get_json()["hora_corte_pedidos"] == "18:00"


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
        "hora_corte_pedidos": "18:00",
        "horarios_comida": {
            "desayuno": {"inicio": "07:00", "fin": "09:00"},
            "almuerzo": {"inicio": "12:00", "fin": "14:00"},
            "merienda": {"inicio": "16:00", "fin": "18:00"},
            "cena": {"inicio": "20:00", "fin": "22:00"},
        },
    }
