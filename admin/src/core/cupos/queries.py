"""Consultas necesarias para la gestión de cupos."""

from datetime import datetime, time

from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import selectinload

from core.database import db
from core.models import Autorizacion, Cupo, Pedido, Sector, Solicitud, TipoComida
from core.models.jefe_sector import jefes_sector


def obtener_tipo_comida(tipo_comida_id):
    """Obtiene un tipo de comida por identificador."""
    return db.session.get(TipoComida, tipo_comida_id)


def obtener_sector(sector_id):
    """Obtiene un sector por identificador, incluso si está inactivo."""
    return db.session.get(Sector, sector_id)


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


def max_cantidad_autorizada_o_entregada(sector_id, tipo_comida_id, fecha):
    """Obtiene el máximo comprometido para un sector y comida en una fecha."""
    ultima_autorizacion = (
        select(Autorizacion.id)
        .where(Autorizacion.solicitud_id == Solicitud.id)
        .order_by(Autorizacion.id.desc())
        .limit(1)
        .correlate(Solicitud)
        .scalar_subquery()
    )
    consulta = (
        select(func.count(Solicitud.id))
        .select_from(Pedido)
        .join(Solicitud, Solicitud.pedido_id == Pedido.id)
        .outerjoin(Autorizacion, Autorizacion.id == ultima_autorizacion)
        .where(
            Pedido.sector_id == sector_id,
            Pedido.tipo_comida_id == tipo_comida_id,
            Pedido.fecha_pedido >= datetime.combine(fecha, time.min),
            Pedido.fecha_pedido <= datetime.combine(fecha, time.max),
            Pedido.fecha_eliminacion.is_(None),
            Solicitud.fecha_eliminacion.is_(None),
            # Una solicitud comprometida se cuenta una sola vez.
            or_(
                Autorizacion.autorizada.is_(True),
                Solicitud.entrega_id.is_not(None),
            ),
        )
    )
    # La autorización y la entrega pueden existir sobre la misma solicitud.
    return db.session.scalar(consulta) or 0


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
