"""Consultas de comidas pedidas, autorizadas y entregadas por solicitud."""

from datetime import datetime, time

from sqlalchemy import case, func, select

from core.database import db
from core.models import Autorizacion, Pedido, Solicitud


def consultar_cantidades_comidas(filtros):
    """Agrega comidas por fecha del pedido, sector, comida o menú histórico."""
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
            func.count(Solicitud.id).label("pedidas"),
            func.coalesce(
                func.sum(case((ultima_decision.is_(True), 1), else_=0)), 0
            ).label("autorizadas"),
            func.count(Solicitud.entrega_id).label("entregadas"),
        )
        .select_from(Solicitud)
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .where(
            Pedido.fecha_eliminacion.is_(None),
            Solicitud.fecha_eliminacion.is_(None),
        )
    )
    desde = filtros.get("fecha") or filtros.get("fecha_desde")
    hasta = filtros.get("fecha") or filtros.get("fecha_hasta")
    if desde is not None:
        consulta = consulta.where(
            Pedido.fecha_pedido >= datetime.combine(desde, time.min)
        )
    if hasta is not None:
        consulta = consulta.where(
            Pedido.fecha_pedido <= datetime.combine(hasta, time.max)
        )
    if filtros.get("sector_id") is not None:
        consulta = consulta.where(Pedido.sector_id == filtros["sector_id"])
    if filtros.get("tipo_comida_id") is not None:
        consulta = consulta.where(
            Pedido.tipo_comida_id == filtros["tipo_comida_id"]
        )
    if filtros.get("tipo_menu_id") is not None:
        consulta = consulta.where(
            Solicitud.tipo_menu_id == filtros["tipo_menu_id"]
        )
    agrupamiento = filtros.get("agrupamiento")
    if agrupamiento is not None:
        grupo = {
            "dia": func.date(Pedido.fecha_pedido),
            "semana": func.date(Pedido.fecha_pedido),
            "mes": func.date(Pedido.fecha_pedido),
            "sector": Pedido.sector_id,
            "comida": Pedido.tipo_comida_id,
            "tipo_menu": Solicitud.tipo_menu_id,
        }[agrupamiento]
        consulta = consulta.add_columns(grupo.label("grupo"))
        consulta = consulta.group_by(grupo).order_by(grupo)
    return db.session.execute(consulta).mappings().all()
