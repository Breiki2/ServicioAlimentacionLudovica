"""Tests del dominio de configuracion general."""

from core.configuracion import services
from core.configuracion.validators import validar_configuracion
from core.database import db
from core.models.configuracion import Configuracion


def test_validar_configuracion_acepta_paginacion_en_rango():
    """Acepta valores enteros entre 1 y 25."""
    datos, errores = validar_configuracion("15")

    assert errores == {}
    assert datos["elementos_por_pagina"] == 15


def test_validar_configuracion_rechaza_paginacion_fuera_de_rango():
    """Rechaza valores que exceden el limite de los listados."""
    datos, errores = validar_configuracion("26")

    assert datos["elementos_por_pagina"] == 26
    assert "elementos_por_pagina" in errores


def test_validar_configuracion_requiere_mensaje_si_mantenimiento_activo():
    """Rechaza activar mantenimiento sin mensaje visible."""
    datos, errores = validar_configuracion("10", "1", "")

    assert datos["modo_mantenimiento"] is True
    assert "mensaje_mantenimiento" in errores


def test_obtener_configuracion_no_crea_fila_si_falta(app):
    """La lectura usa defaults sin escribir en la base."""
    with app.app_context():
        configuracion = services.obtener_configuracion()

        assert configuracion.elementos_por_pagina == 10
        assert configuracion.modo_mantenimiento is False
        assert db.session.get(Configuracion, 1) is None


def test_actualizar_configuracion_crea_fila_unica(app):
    """La actualizacion crea la fila unica si el seed todavia no corrio."""
    with app.app_context():
        configuracion, errores = services.actualizar_configuracion(
            "12",
            True,
            "Sistema en mantenimiento.",
        )

        assert errores == {}
        assert configuracion.id == 1
        assert configuracion.elementos_por_pagina == 12
        assert configuracion.modo_mantenimiento is True
        assert configuracion.mensaje_mantenimiento == "Sistema en mantenimiento."
        assert db.session.get(Configuracion, 1) is not None


def test_validar_configuracion_acepta_horarios_continuos_24hs():
    """Acepta horarios continuos de cuatro comidas cubriendo 24 horas."""
    datos, errores = validar_configuracion(
        "10",
        horarios_comida={
            "desayuno": ("05:30", "11:30"),
            "almuerzo": ("11:30", "15:30"),
            "merienda": ("15:30", "19:30"),
            "cena": ("19:30", "05:30"),
        },
    )

    assert errores == {}
    assert datos["horarios_comida"]["cena"][1].strftime("%H:%M") == "05:30"


def test_validar_configuracion_rechaza_hueco_entre_comidas():
    """Rechaza configuraciones con brechas horarias entre comidas consecutivas."""
    _, errores = validar_configuracion(
        "10",
        horarios_comida={
            "desayuno": ("06:00", "10:00"),
            "almuerzo": ("11:00", "15:00"),
            "merienda": ("15:00", "19:00"),
            "cena": ("19:00", "06:00"),
        },
    )

    assert "horario_almuerzo" in errores


def test_validar_configuracion_rechaza_hueco_entre_cena_y_desayuno():
    """Rechaza que el fin de la cena no coincida con el inicio del desayuno."""
    _, errores = validar_configuracion(
        "10",
        horarios_comida={
            "desayuno": ("06:00", "11:00"),
            "almuerzo": ("11:00", "15:00"),
            "merienda": ("15:00", "19:00"),
            "cena": ("19:00", "23:00"),
        },
    )

    assert "horario_cena" in errores
