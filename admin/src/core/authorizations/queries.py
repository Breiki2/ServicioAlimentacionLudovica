"""Consultas de persistencia para el flujo de autorizaciones."""

from datetime import datetime, time

from sqlalchemy import case, func, select

from core.database import db
from core.models import (
    Autorizacion,
    Estado,
    Pedido,
    Personal,
    Sector,
    Solicitud,
    TipoComida,
    TipoMenu,
)


def obtener_pedido_activo(request_id, bloquear=False):
    """Obtiene un pedido no eliminado y opcionalmente bloquea su fila."""
    consulta = select(Pedido).where(
        Pedido.id == request_id,
        Pedido.fecha_eliminacion.is_(None),
    )
    if bloquear:
        consulta = consulta.with_for_update()
    return db.session.scalar(consulta)


def pedido_tiene_autorizaciones_positivas(pedido_id):
    """Indica si alguna solicitud activa del pedido ya fue autorizada."""
    solicitudes = select(Solicitud.id).where(
        Solicitud.pedido_id == pedido_id,
        Solicitud.fecha_eliminacion.is_(None),
    )
    autorizacion_id = db.session.scalar(
        select(Autorizacion.id)
        .where(
            Autorizacion.solicitud_id.in_(solicitudes),
            Autorizacion.autorizada.is_(True),
        )
        .limit(1)
    )
    return autorizacion_id is not None


def obtener_estado_por_nombre(nombre):
    """Obtiene un estado sin distinguir mayúsculas y minúsculas."""
    return db.session.scalar(
        select(Estado).where(func.lower(Estado.nombre) == nombre.casefold())
    )


def listar_solicitudes_activas(pedido_id):
    """Lista las solicitudes no eliminadas de un pedido."""
    consulta = select(Solicitud).where(
        Solicitud.pedido_id == pedido_id,
        Solicitud.fecha_eliminacion.is_(None),
    )
    return db.session.scalars(consulta).all()


def obtener_ultima_autorizacion(solicitud_id):
    """Obtiene la autorización más reciente asociada a una solicitud."""
    consulta = (
        select(Autorizacion)
        .where(Autorizacion.solicitud_id == solicitud_id)
        .order_by(Autorizacion.id.desc())
        .limit(1)
    )
    return db.session.scalar(consulta)


def obtener_detalle_para_autorizacion(pedido_id):
    """Obtiene los datos nominados y las autorizaciones de un pedido."""
    consulta = (
        select(Solicitud, Personal, TipoMenu, Autorizacion)
        .join(Personal, Personal.id == Solicitud.personal_id)
        .join(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
        .outerjoin(Autorizacion, Autorizacion.solicitud_id == Solicitud.id)
        .where(
            Solicitud.pedido_id == pedido_id,
            Solicitud.fecha_eliminacion.is_(None),
        )
        .order_by(Solicitud.id, Autorizacion.id)
    )
    return db.session.execute(consulta).all()


def obtener_datos_generales_pedido(pedido_id):
    """Obtiene sector, comida y estado para la respuesta del pedido."""
    consulta = (
        select(Pedido, Sector, TipoComida, Estado)
        .join(Sector, Sector.id == Pedido.sector_id)
        .join(TipoComida, TipoComida.id == Pedido.tipo_comida_id)
        .join(Estado, Estado.id == Pedido.estado_id)
        .where(Pedido.id == pedido_id)
    )
    return db.session.execute(consulta).one_or_none()


def listar_pedidos_para_autorizacion(filtros, pagina, por_pagina):
    """Lista pedidos autorizables según filtros y paginación."""
    condiciones = _condiciones_pedidos_autorizacion(filtros)
    total = db.session.scalar(
        select(func.count(Pedido.id)).where(*condiciones)
    ) or 0
    consulta = (
        select(Pedido, Sector, TipoComida, Estado)
        .join(Sector, Sector.id == Pedido.sector_id)
        .join(TipoComida, TipoComida.id == Pedido.tipo_comida_id)
        .join(Estado, Estado.id == Pedido.estado_id)
        .where(*condiciones)
        .order_by(Pedido.fecha_pedido.desc(), Pedido.id.desc())
        .offset((pagina - 1) * por_pagina)
        .limit(por_pagina)
    )
    pedidos = db.session.execute(consulta).all()
    return pedidos, total


def resumir_solicitudes_por_pedido(pedido_ids):
    """Calcula cantidades pedidas y última decisión por pedido y menú."""
    if not pedido_ids:
        return []

    ultima_autorizacion = (
        select(
            Autorizacion.solicitud_id.label("solicitud_id"),
            func.max(Autorizacion.id).label("autorizacion_id"),
        )
        .group_by(Autorizacion.solicitud_id)
        .subquery()
    )
    consulta = (
        select(
            Pedido.id,
            TipoComida.id,
            TipoComida.nombre,
            TipoMenu.id,
            TipoMenu.nombre,
            func.count(Solicitud.id),
            func.sum(case((Autorizacion.autorizada.is_(True), 1), else_=0)),
            func.sum(
                case(
                    (
                        Autorizacion.autorizada.is_(False),
                        1,
                    ),
                    else_=0,
                )
            ),
            func.count(Autorizacion.id),
            func.sum(case((Solicitud.estado.is_(False), 1), else_=0)),
            func.sum(case((Solicitud.estado.is_(True), 1), else_=0)),
        )
        .select_from(Pedido)
        .join(TipoComida, TipoComida.id == Pedido.tipo_comida_id)
        .join(Solicitud, Solicitud.pedido_id == Pedido.id)
        .join(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
        .outerjoin(
            ultima_autorizacion,
            ultima_autorizacion.c.solicitud_id == Solicitud.id,
        )
        .outerjoin(
            Autorizacion,
            Autorizacion.id == ultima_autorizacion.c.autorizacion_id,
        )
        .where(
            Pedido.id.in_(pedido_ids),
            Solicitud.fecha_eliminacion.is_(None),
        )
        .group_by(
            Pedido.id,
            TipoComida.id,
            TipoComida.nombre,
            TipoMenu.id,
            TipoMenu.nombre,
        )
        .order_by(Pedido.id, TipoMenu.nombre)
    )
    return db.session.execute(consulta).all()


def listar_fechas_con_pedidos(filtros):
    """Devuelve las fechas con pedidos que cumplen los filtros actuales."""
    consulta = (
        select(Pedido.fecha_pedido)
        .where(*_condiciones_pedidos_autorizacion(filtros))
        .distinct()
        .order_by(Pedido.fecha_pedido)
    )
    fechas = db.session.scalars(consulta).all()
    return sorted({fecha.date() for fecha in fechas})


ESTADOS_CALENDARIO = ("confirmado", "autorizado", "rechazado")


def contar_pedidos_por_fecha_y_estado(filtros):
    """Cuenta pedidos por día y estado; sin estado filtrado, cuenta todos."""
    consulta = (
        select(
            Pedido.fecha_pedido,
            func.lower(Estado.nombre),
            func.count(Pedido.id),
        )
        .join(Estado, Estado.id == Pedido.estado_id)
        .where(
            *_condiciones_pedidos_autorizacion(
                filtros, estados_por_defecto=ESTADOS_CALENDARIO
            )
        )
        .group_by(Pedido.fecha_pedido, func.lower(Estado.nombre))
    )
    return db.session.execute(consulta).all()


def _condiciones_pedidos_autorizacion(
    filtros, estados_por_defecto=("confirmado", "autorizado")
):
    """Construye condiciones comunes para listado y fechas disponibles."""
    solicitudes_activas = select(Solicitud.pedido_id).where(
        Solicitud.fecha_eliminacion.is_(None)
    )
    condiciones = [
        Pedido.fecha_eliminacion.is_(None),
        Pedido.id.in_(solicitudes_activas),
    ]

    fecha = filtros.get("fecha")
    desde = fecha or filtros.get("fecha_desde")
    hasta = fecha or filtros.get("fecha_hasta")
    if desde is not None:
        condiciones.append(
            Pedido.fecha_pedido >= datetime.combine(desde, time.min)
        )
    if hasta is not None:
        condiciones.append(
            Pedido.fecha_pedido <= datetime.combine(hasta, time.max)
        )
    if filtros.get("sector_id") is not None:
        condiciones.append(Pedido.sector_id == filtros["sector_id"])
    if filtros.get("tipo_comida_id") is not None:
        condiciones.append(Pedido.tipo_comida_id == filtros["tipo_comida_id"])
    # Menú y condición se evalúan sobre una misma solicitud del pedido.
    por_solicitud = []
    if filtros.get("tipo_menu_id") is not None:
        por_solicitud.append(Solicitud.tipo_menu_id == filtros["tipo_menu_id"])
    if filtros.get("condicion") in ("regular", "excepcion"):
        por_solicitud.append(
            Solicitud.estado.is_(filtros["condicion"] == "excepcion")
        )
    if por_solicitud:
        pedidos_coincidentes = select(Solicitud.pedido_id).where(
            *por_solicitud, Solicitud.fecha_eliminacion.is_(None)
        )
        condiciones.append(Pedido.id.in_(pedidos_coincidentes))

    if filtros.get("estado"):
        estados = [filtros["estado"]]
    else:
        estados = list(estados_por_defecto)
    estados_ids = select(Estado.id).where(
        func.lower(Estado.nombre).in_(estados)
    )
    condiciones.append(Pedido.estado_id.in_(estados_ids))
    return condiciones
