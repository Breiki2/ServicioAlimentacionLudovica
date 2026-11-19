"""Consultas de comidas pedidas, autorizadas y entregadas por solicitud."""

from sqlalchemy import case, func, select

from core.database import db
from core.models import Autorizacion, Estado, Pedido, Sector, Solicitud, TipoComida, TipoMenu


def consultar_cantidades_comidas(filtros):
    """Agrega comidas por los criterios solicitados usando datos históricos."""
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
            func.count(case((Solicitud.estado.is_(False), 1))).label("regulares"),
            func.count(case((Solicitud.estado.is_(True), 1))).label("excepciones"),
            func.count(case((Solicitud.estado.is_(None), 1))).label("sin_condicion"),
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
            Pedido.fecha_pedido >= desde
        )
    if hasta is not None:
        consulta = consulta.where(
            Pedido.fecha_pedido <= hasta
        )
    if filtros.get("sector_id") is not None:
        consulta = consulta.where(Pedido.sector_id == filtros["sector_id"])
    if filtros.get("tipo_comida_id") is not None:
        consulta = consulta.where(
            Solicitud.tipo_comida_id == filtros["tipo_comida_id"]
        )
    if filtros.get("tipo_menu_id") is not None:
        consulta = consulta.where(
            Solicitud.tipo_menu_id == filtros["tipo_menu_id"]
        )
    if filtros.get("estado") is not None:
        consulta = consulta.join(Estado, Estado.id == Pedido.estado_id).where(
            func.lower(Estado.nombre) == filtros["estado"]
        )
    if filtros.get("condicion") in {"regular", "excepcion"}:
        consulta = consulta.where(
            Solicitud.estado.is_(filtros["condicion"] == "excepcion")
        )
    agrupamiento = filtros.get("agrupamiento")
    if agrupamiento is not None:
        fecha = func.date(Pedido.fecha_pedido)
        expresiones = {
            "dia": fecha,
            "semana": fecha,
            "mes": fecha,
            "sector": Pedido.sector_id,
            "comida": Solicitud.tipo_comida_id,
            "tipo_menu": Solicitud.tipo_menu_id,
        }
        criterios = agrupamiento.split(",")
        columnas = [expresiones[criterio] for criterio in criterios]
        consulta = consulta.add_columns(
            *(columna.label(criterio) for criterio, columna in zip(criterios, columnas))
        ).group_by(*columnas)
    return db.session.execute(consulta).mappings().all()


def nombres_de_grupos(agrupamiento, ids):
    """Resuelve etiquetas de catálogos incluso para registros históricos."""
    modelo = {"sector": Sector, "comida": TipoComida, "tipo_menu": TipoMenu}.get(agrupamiento)
    if modelo is None or not ids:
        return {}
    nombres = dict(db.session.execute(
        select(modelo.id, modelo.nombre).where(modelo.id.in_(ids))
    ).all())
    if agrupamiento == "sector":
        nombres = {
            id_: "Residentes" if nombre.strip().casefold() == "residentes" else nombre
            for id_, nombre in nombres.items()
        }
    return nombres
