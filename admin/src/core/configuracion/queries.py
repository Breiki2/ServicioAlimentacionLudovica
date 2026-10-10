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
