"""Consultas necesarias para la gestión de cupos."""

from sqlalchemy import select

from core.database import db
from core.models import Cupo, Sector, TipoComida
from core.models.jefe_sector import jefes_sector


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


def obtener_cupo_por_id(quota_id):
    """Obtiene un cupo con sus datos de sector y comida."""
    return db.session.scalar(select(Cupo).where(Cupo.id == quota_id))


def obtener_sector_activo_de_jefe(usuario_id):
    """Obtiene el sector activo del Jefe de Servicio autenticado."""
    return db.session.scalar(
        select(Sector.id)
        .join(jefes_sector, Sector.id == jefes_sector.c.sector_id)
        .where(
            jefes_sector.c.usuario_id == usuario_id,
            Sector.activo.is_(True),
            Sector.fecha_eliminacion.is_(None),
        )
    )
