"""Consultas a la base de datos para el módulo de entregas."""

from datetime import datetime, time
from sqlalchemy import func, select
from core.database import db
from core.models import Autorizacion, Pedido, Solicitud, TipoComida, TipoMenu, Entrega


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
        consulta = consulta.where(Pedido.tipo_comida_id == filtros["tipo_comida_id"])

    consulta = consulta.group_by(
        TipoComida.id, TipoComida.nombre, TipoMenu.id, TipoMenu.nombre
    ).order_by(TipoComida.nombre, TipoMenu.nombre)

    return db.session.execute(consulta).mappings().all()


def listar_entregas(filtros, pagina, por_pagina):
    """Lista entregas únicas aplicando fecha, sector y tipo de comida."""
    condiciones = []
    fecha = filtros.get("fecha")
    if fecha is not None:
        condiciones.extend(
            (
                Entrega.fecha >= datetime.combine(fecha, time.min),
                Entrega.fecha <= datetime.combine(fecha, time.max),
            )
        )
    if filtros.get("sector_id") is not None:
        condiciones.append(Pedido.sector_id == filtros["sector_id"])
    if filtros.get("tipo_comida_id") is not None:
        condiciones.append(Pedido.tipo_comida_id == filtros["tipo_comida_id"])

    ids = (
        select(Entrega.id)
        .join(Solicitud, Solicitud.entrega_id == Entrega.id)
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .where(*condiciones)
        .group_by(Entrega.id, Entrega.fecha)
    )
    total = db.session.scalar(select(func.count()).select_from(ids.subquery())) or 0
    ids = ids.order_by(Entrega.fecha.desc(), Entrega.id.desc())
    ids = ids.offset((pagina - 1) * por_pagina).limit(por_pagina)
    entrega_ids = list(db.session.scalars(ids))
    if not entrega_ids:
        return [], total

    entregas = db.session.scalars(
        select(Entrega)
        .where(Entrega.id.in_(entrega_ids))
        .order_by(Entrega.fecha.desc(), Entrega.id.desc())
    ).all()
    return entregas, total


def obtener_entrega(delivery_id):
    """Obtiene una entrega por su identificador."""
    return db.session.get(Entrega, delivery_id)
