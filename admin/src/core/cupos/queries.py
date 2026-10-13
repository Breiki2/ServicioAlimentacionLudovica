"""Consultas necesarias para la gestión de cupos."""

from sqlalchemy import select

from core.database import db
from core.models import Cupo, TipoComida


def obtener_tipo_comida(tipo_comida_id):
    """Obtiene un tipo de comida por identificador."""
    return db.session.get(TipoComida, tipo_comida_id)


def obtener_cupo(sector_id, tipo_comida_id):
    """Obtiene el cupo vigente para un sector y una comida."""
    return db.session.scalar(
        select(Cupo).where(
            Cupo.sector_id == sector_id,
            Cupo.tipo_comida_id == tipo_comida_id,
        )
    )
