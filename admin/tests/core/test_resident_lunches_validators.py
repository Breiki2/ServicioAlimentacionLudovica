"""Pruebas de validación de generación de almuerzos de residentes."""

from datetime import date

import pytest

from core.resident_lunches.validators import validar_generacion


HOY = date(2026, 11, 16)


def test_rango_y_exclusiones_validos():
    """Un rango inclusivo y exclusiones válidas se normalizan."""
    datos, errores = validar_generacion(
        {"fecha_inicio": "2026-11-16", "fecha_fin": "2026-11-18", "excluidos": [1, 2]},
        hoy=HOY,
    )
    assert not errores
    assert datos == {"fecha_inicio": HOY, "fecha_fin": date(2026, 11, 18), "excluidos": [1, 2]}


@pytest.mark.parametrize(
    "datos,campo",
    [
        (None, "general"),
        ({"fecha_inicio": "2026-11-15", "fecha_fin": "2026-11-16"}, "fecha_inicio"),
        ({"fecha_inicio": "2026-11-18", "fecha_fin": "2026-11-16"}, "fecha_fin"),
        ({"fecha_inicio": "2026-02-30", "fecha_fin": "2026-11-16"}, "fecha_inicio"),
        ({"fecha_inicio": "2026-11-16", "fecha_fin": "2026-11-16", "excluidos": [True]}, "excluidos"),
        ({"fecha_inicio": "2026-11-16", "fecha_fin": "2026-11-16", "excluidos": [1, 1]}, "excluidos"),
        ({"fecha_inicio": "2026-11-16", "fecha_fin": "2026-11-16", "sector_id": 1}, "sector_id"),
    ],
)
def test_rechaza_entradas_invalidas(datos, campo):
    """Se rechazan fechas inválidas y exclusiones no válidas."""
    _, errores = validar_generacion(datos, hoy=HOY)
    assert campo in errores
