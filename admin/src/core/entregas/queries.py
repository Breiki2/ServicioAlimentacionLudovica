"""Consultas a la base de datos para el módulo de entregas."""

from datetime import datetime, time
from sqlalchemy import func, select
from core.database import db
from core.models import Autorizacion, Pedido, Solicitud, TipoComida, TipoMenu


def consultar_resumen_entregas(filtros):
    """Consulta comidas autorizadas y entregadas agrupadas por comida y menú.

    Args:
        filtros (dict): Filtros opcionales con 'fecha', 'tipo_comida_id', 'sector_id'.

    Returns:
        list[dict]: Filas mapeadas con tipo_comida, tipo_menu, autorizadas y entregadas.
    """
    ultima_decision = (
        select(Autorizacion.autorizada)
        .where(Autorizacion.solicitud_id == Solicitud.id)
        .order_by(Autorizacion.id.desc())
        .limit(1)
        .correlate(Solicitud)
        .scalar_subquery()
    )

    consulta = (
        select(
            TipoComida.id.label("tipo_comida_id"),
            TipoComida.nombre.label("tipo_comida_nombre"),
            TipoMenu.id.label("tipo_menu_id"),
            TipoMenu.nombre.label("tipo_menu_nombre"),
            func.count(Solicitud.id).label("autorizadas"),
            func.count(Solicitud.entrega_id).label("entregadas"),
        )
        .select_from(Solicitud)
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .join(TipoComida, TipoComida.id == Pedido.tipo_comida_id)
        .join(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
        .where(
            Pedido.fecha_eliminacion.is_(None),
            Solicitud.fecha_eliminacion.is_(None),
            ultima_decision.is_(True),
        )
    )

    if filtros.get("fecha") is not None:
        fecha = filtros["fecha"]
        consulta = consulta.where(
            Pedido.fecha_pedido >= datetime.combine(fecha, time.min),
            Pedido.fecha_pedido <= datetime.combine(fecha, time.max),
        )

    if filtros.get("sector_id") is not None:
        consulta = consulta.where(Pedido.sector_id == filtros["sector_id"])

    if filtros.get("tipo_comida_id") is not None:
        consulta = consulta.where(
            Pedido.tipo_comida_id == filtros["tipo_comida_id"]
        )

    consulta = (
        consulta
        .group_by(TipoComida.id, TipoComida.nombre, TipoMenu.id, TipoMenu.nombre)
        .order_by(TipoComida.nombre, TipoMenu.nombre)
    )

    return db.session.execute(consulta).mappings().all()

