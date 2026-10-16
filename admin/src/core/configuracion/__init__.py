"""Fachada pública del módulo de configuración general."""

from core.configuracion.services import (
    actualizar_configuracion,
    obtener_configuracion,
    obtener_elementos_por_pagina,
    serializar_configuracion,
)

__all__ = [
    "actualizar_configuracion",
    "obtener_configuracion",
    "obtener_elementos_por_pagina",
    "serializar_configuracion",
]
