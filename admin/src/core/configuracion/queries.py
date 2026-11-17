"""Consultas de lectura para la configuración general del sistema."""

from sqlalchemy import select

from core.database import db
from core.models.configuracion import Configuracion

CONFIGURACION_ID = 1


def get_configuracion() -> Configuracion | None:
    """Obtiene la fila única de configuración general.

    Returns:
        Configuracion | None: La configuración vigente o None si todavía no existe.
    """
    stmt = select(Configuracion).where(Configuracion.id == CONFIGURACION_ID)
    return db.session.scalar(stmt)


def get_estado_mantenimiento() -> tuple[bool, str] | None:
    """Lee solo las columnas requeridas para decidir el mantenimiento."""
    stmt = select(
        Configuracion.modo_mantenimiento,
        Configuracion.mensaje_mantenimiento,
    ).where(Configuracion.id == CONFIGURACION_ID)
    fila = db.session.execute(stmt).one_or_none()
    return (fila[0], fila[1]) if fila is not None else None


def get_elementos_por_pagina() -> int | None:
    """Lee el tamaño de página sin cargar el resto de la configuración."""
    stmt = select(Configuracion.elementos_por_pagina).where(
        Configuracion.id == CONFIGURACION_ID
    )
    return db.session.scalar(stmt)
