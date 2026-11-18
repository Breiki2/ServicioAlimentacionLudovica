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


def test_settings_deriva_horarios_fin_desde_el_siguiente_inicio(app):
    """Al enviar solo hora_inicio_* se calcula cada fin con el inicio siguiente."""
    from datetime import time
    from core.configuracion import services

    client = app.test_client()
    with client.session_transaction() as session:
        session["user"] = {
            "id": 1,
            "email": "admin@example.com",
            "nombre": "Admin",
            "apellido": "Demo",
            "rol": "Administrador",
        }

    response = client.post(
        "/settings",
        data={
            "elementos_por_pagina": "10",
            "mensaje_mantenimiento": "",
            "hora_corte_pedidos": "18:00",
            "hora_inicio_desayuno": "06:30",
            "hora_inicio_almuerzo": "11:30",
            "hora_inicio_merienda": "15:30",
            "hora_inicio_cena": "19:30",
        },
    )

    assert response.status_code == 302
    with app.app_context():
        cfg = services.obtener_configuracion()
        assert cfg.hora_inicio_desayuno == time(6, 30)
        assert cfg.hora_fin_desayuno == time(11, 30)
        assert cfg.hora_fin_almuerzo == time(15, 30)
        assert cfg.hora_fin_merienda == time(19, 30)
        assert cfg.hora_fin_cena == time(6, 30)
