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
