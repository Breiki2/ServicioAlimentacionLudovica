"""Consultas necesarias para la gestión de cupos."""

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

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


def listar_cupos(filtros, pagina, por_pagina):
    """Lista cupos filtrados y devuelve también el total de coincidencias."""
    condiciones = [Sector.fecha_eliminacion.is_(None)]
    if filtros.get("sector_id") is not None:
        condiciones.append(Cupo.sector_id == filtros["sector_id"])
    if filtros.get("tipo_comida_id") is not None:
        condiciones.append(Cupo.tipo_comida_id == filtros["tipo_comida_id"])

    total = db.session.scalar(
        select(func.count(Cupo.id)).join(Cupo.Sector).where(*condiciones)
    )
    stmt = (
        select(Cupo)
        .join(Cupo.Sector)
        .options(selectinload(Cupo.Sector), selectinload(Cupo.tipo_comida))
        .where(*condiciones)
        .order_by(func.lower(Sector.nombre), Sector.id, Sector.activo, Cupo.tipo_comida_id, Cupo.id)
        .offset((pagina - 1) * por_pagina)
        .limit(por_pagina)
    )
    return list(db.session.scalars(stmt)), total
