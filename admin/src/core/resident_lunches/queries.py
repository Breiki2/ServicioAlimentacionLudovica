"""Consultas de almuerzos autorizados para residentes."""

from datetime import datetime, time

from sqlalchemy import func, select

from core.database import db
from core.models import Estado, Pedido, Personal, Sector, Solicitud, TipoComida, TipoPersonal


def sector_residentes():
    """Bloquea el sector para serializar generaciones concurrentes."""
    return db.session.scalar(
        select(Sector).where(
            func.lower(Sector.nombre) == "residentes",
            Sector.fecha_eliminacion.is_(None),
        ).with_for_update()
    )


def residentes_activos():
    """Bloquea las fichas en el mismo orden que la creación de pedidos."""
    return list(db.session.scalars(
        select(Personal).join(TipoPersonal).where(
            func.lower(TipoPersonal.nombre) == "residente",
            Personal.estado.is_(True), Personal.fecha_eliminacion.is_(None),
        ).order_by(Personal.id).with_for_update(of=Personal)
    ))


def catalogos():
    """Obtiene el almuerzo y el estado autorizado."""
    comida = db.session.scalar(select(TipoComida).where(func.lower(TipoComida.nombre) == "almuerzo"))
    estado = db.session.scalar(select(Estado).where(func.lower(Estado.nombre) == "autorizado"))
    return comida, estado


def pedidos_sector(sector_id, inicio, fin):
    """Obtiene los pedidos vigentes del sector para el período."""
    return list(db.session.scalars(select(Pedido).where(
        Pedido.sector_id == sector_id,
        Pedido.fecha_pedido.between(datetime.combine(inicio, time.min), datetime.combine(fin, time.max)),
        Pedido.fecha_eliminacion.is_(None),
    ).order_by(Pedido.id).with_for_update()))


def solicitudes_existentes(personas, comida_id, inicio, fin):
    """Obtiene asignaciones de almuerzo activas de cualquier sector."""
    return db.session.execute(
        select(Solicitud.personal_id, Pedido.fecha_pedido, Sector.nombre)
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .join(Sector, Sector.id == Pedido.sector_id)
        .where(
            Solicitud.personal_id.in_(personas),
            Solicitud.fecha_eliminacion.is_(None), Pedido.fecha_eliminacion.is_(None),
            Pedido.tipo_comida_id == comida_id,
            Pedido.fecha_pedido.between(datetime.combine(inicio, time.min), datetime.combine(fin, time.max)),
        ).order_by(Pedido.id, Solicitud.id)
    ).all()
