"""Consultas para crear y consultar pedidos agrupados por fecha."""

from sqlalchemy import func, select

from core.database import db
from core.models import (
    Autorizacion, Cupo, Estado, Pedido, Personal, Sector, Solicitud,
    TipoComida, TipoMenu, User,
)
from core.models.jefe_sector import jefes_sector


def obtener_solicitudes_por_pedido(pedido_id):
    """Obtiene solicitudes activas de un pedido."""
    return db.session.scalars(
        select(Solicitud).where(
            Solicitud.pedido_id == pedido_id,
            Solicitud.fecha_eliminacion.is_(None),
        )
    ).all()


def obtener_pedido_por_id(request_id, bloquear=False):
    """Obtiene un pedido activo y opcionalmente bloquea su fila."""
    consulta = select(Pedido).where(
        Pedido.id == request_id,
        Pedido.fecha_eliminacion.is_(None),
    )
    if bloquear:
        consulta = consulta.with_for_update().execution_options(populate_existing=True)
    return db.session.scalar(consulta)


def obtener_pedido_sector_fecha(sector_id, fecha, bloquear=False):
    """Obtiene el pedido activo de un sector y fecha."""
    consulta = select(Pedido).where(
        Pedido.sector_id == sector_id,
        Pedido.fecha_pedido == fecha,
        Pedido.fecha_eliminacion.is_(None),
    )
    if bloquear:
        consulta = consulta.with_for_update()
    return db.session.scalar(consulta)


def pedido_tiene_historial(pedido_id):
    """Indica si alguna solicitud fue autorizada o entregada."""
    consulta = (
        select(Solicitud.id)
        .outerjoin(Autorizacion, Autorizacion.solicitud_id == Solicitud.id)
        .where(
            Solicitud.pedido_id == pedido_id,
            (Autorizacion.id.is_not(None) | Solicitud.entrega_id.is_not(None)),
        )
        .limit(1)
    )
    return db.session.scalar(consulta) is not None


def listar_pedidos_por_sector(sector_id, filtros, pagina, por_pagina):
    """Lista pedidos agrupados por fecha con totales del conjunto."""
    condiciones = [
        Pedido.sector_id == sector_id,
        Pedido.fecha_eliminacion.is_(None),
    ]
    if filtros.get("fecha_desde") is not None:
        condiciones.append(Pedido.fecha_pedido >= filtros["fecha_desde"])
    if filtros.get("fecha_hasta") is not None:
        condiciones.append(Pedido.fecha_pedido <= filtros["fecha_hasta"])
    if filtros.get("estado") is not None:
        estados = select(Estado.id).where(func.lower(Estado.nombre) == filtros["estado"])
        condiciones.append(Pedido.estado_id.in_(estados))
    if filtros.get("tipo_comida_id") is not None:
        comidas = select(Solicitud.pedido_id).where(
            Solicitud.tipo_comida_id == filtros["tipo_comida_id"],
            Solicitud.fecha_eliminacion.is_(None),
        )
        condiciones.append(Pedido.id.in_(comidas))
    if filtros.get("tipo_menu_id") is not None:
        menus = select(Solicitud.pedido_id).where(
            Solicitud.tipo_menu_id == filtros["tipo_menu_id"],
            Solicitud.fecha_eliminacion.is_(None),
        )
        condiciones.append(Pedido.id.in_(menus))

    ids_filtrados = select(Pedido.id).where(*condiciones)
    total_pedidos = db.session.scalar(
        select(func.count()).select_from(ids_filtrados.subquery())
    ) or 0
    total_solicitudes = db.session.scalar(
        select(func.count(Solicitud.id))
        .where(
            Solicitud.pedido_id.in_(ids_filtrados),
            Solicitud.fecha_eliminacion.is_(None),
        )
    ) or 0
    cantidad = (
        select(func.count(Solicitud.id))
        .where(
            Solicitud.pedido_id == Pedido.id,
            Solicitud.fecha_eliminacion.is_(None),
        )
        .correlate(Pedido)
        .scalar_subquery()
    )
    consulta = (
        select(Pedido, Estado, cantidad)
        .join(Estado, Estado.id == Pedido.estado_id)
        .where(Pedido.id.in_(ids_filtrados))
        .order_by(Pedido.fecha_pedido.desc(), Pedido.id.desc())
        .offset((pagina - 1) * por_pagina)
        .limit(por_pagina)
    )
    pedidos = db.session.execute(consulta).all()

    por_comida = db.session.execute(
        select(TipoComida.id, TipoComida.nombre, func.count(Solicitud.id))
        .select_from(Solicitud)
        .join(TipoComida, TipoComida.id == Solicitud.tipo_comida_id)
        .where(
            Solicitud.pedido_id.in_(ids_filtrados),
            Solicitud.fecha_eliminacion.is_(None),
        )
        .group_by(TipoComida.id, TipoComida.nombre)
        .order_by(TipoComida.nombre)
    ).all()
    por_menu = db.session.execute(
        select(TipoMenu.id, TipoMenu.nombre, func.count(Solicitud.id))
        .select_from(Solicitud)
        .join(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
        .where(
            Solicitud.pedido_id.in_(ids_filtrados),
            Solicitud.fecha_eliminacion.is_(None),
        )
        .group_by(TipoMenu.id, TipoMenu.nombre)
        .order_by(TipoMenu.nombre)
    ).all()
    return pedidos, total_pedidos, total_solicitudes, por_comida, por_menu


def obtener_pedido_detalle(request_id):
    """Obtiene un pedido con solicitudes, comidas y autorizaciones."""
    consulta = (
        select(
            Pedido, Estado, Sector, User, Solicitud, Personal, TipoMenu,
            TipoComida, Autorizacion,
        )
        .join(Estado, Estado.id == Pedido.estado_id)
        .join(Sector, Sector.id == Pedido.sector_id)
        .join(User, User.id == Pedido.usuario_id)
        .outerjoin(
            Solicitud,
            (Solicitud.pedido_id == Pedido.id)
            & Solicitud.fecha_eliminacion.is_(None),
        )
        .outerjoin(Personal, Personal.id == Solicitud.personal_id)
        .outerjoin(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
        .outerjoin(TipoComida, TipoComida.id == Solicitud.tipo_comida_id)
        .outerjoin(Autorizacion, Autorizacion.solicitud_id == Solicitud.id)
        .where(Pedido.id == request_id, Pedido.fecha_eliminacion.is_(None))
        .order_by(Solicitud.id, Autorizacion.id)
    )
    return db.session.execute(consulta).all()


def obtener_sector_activo_de_jefe(usuario_id):
    """Obtiene el sector activo asociado al Jefe de Servicio."""
    return db.session.scalar(
        select(Sector)
        .join(jefes_sector, Sector.id == jefes_sector.c.sector_id)
        .where(
            jefes_sector.c.usuario_id == usuario_id,
            Sector.activo.is_(True),
            Sector.fecha_eliminacion.is_(None),
        )
    )


def obtener_comidas_por_nombre(nombres):
    """Obtiene tipos de comida por nombre."""
    consulta = select(TipoComida).where(
        func.lower(TipoComida.nombre).in_([nombre.lower() for nombre in nombres])
    )
    return {
        comida.nombre.strip().lower(): comida
        for comida in db.session.scalars(consulta)
    }


def bloquear_cupos(sector_id, tipo_comida_ids):
    """Carga y bloquea cupos para altas concurrentes."""
    return list(db.session.scalars(
        select(Cupo)
        .where(
            Cupo.sector_id == sector_id,
            Cupo.tipo_comida_id.in_(tipo_comida_ids),
        )
        .order_by(Cupo.tipo_comida_id, Cupo.id)
        .with_for_update()
    ))


def obtener_personal_por_ids(personal_ids):
    """Bloquea fichas en orden estable."""
    return {
        persona.id: persona
        for persona in db.session.scalars(
            select(Personal)
            .where(Personal.id.in_(personal_ids))
            .order_by(Personal.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    }


def solicitudes_residentes_en_otros_sectores(personas, comidas, fechas, sector_id):
    """Busca asignaciones de residentes fuera del sector solicitado."""
    if not personas or not comidas or not fechas:
        return []
    return db.session.execute(
        select(Solicitud.personal_id, Pedido.fecha_pedido, TipoComida.nombre, Sector.nombre)
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .join(Sector, Sector.id == Pedido.sector_id)
        .join(TipoComida, TipoComida.id == Solicitud.tipo_comida_id)
        .where(
            Solicitud.personal_id.in_(personas),
            Solicitud.tipo_comida_id.in_(comidas),
            Pedido.sector_id != sector_id,
            Pedido.fecha_pedido.between(min(fechas), max(fechas)),
            Pedido.fecha_eliminacion.is_(None),
            Solicitud.fecha_eliminacion.is_(None),
        )
        .order_by(Pedido.fecha_pedido, Solicitud.personal_id, Pedido.id)
    ).all()


def obtener_estado_confirmado():
    """Obtiene el estado inicial confirmado."""
    return db.session.scalar(
        select(Estado).where(func.lower(Estado.nombre) == "confirmado")
    )


def obtener_solicitudes_del_periodo(
    sector_id, tipo_comida_id, fecha_inicio, fecha_fin, pedido_excluido=None
):
    """Lee solicitudes para contar regulares y detectar duplicados."""
    consulta = (
        select(Solicitud.personal_id, Pedido.fecha_pedido, Solicitud.estado)
        .join(Pedido, Solicitud.pedido_id == Pedido.id)
        .where(
            Pedido.sector_id == sector_id,
            Solicitud.tipo_comida_id == tipo_comida_id,
            Pedido.fecha_pedido.between(fecha_inicio, fecha_fin),
            Pedido.fecha_eliminacion.is_(None),
            Solicitud.fecha_eliminacion.is_(None),
        )
    )
    if pedido_excluido is not None:
        consulta = consulta.where(Pedido.id != pedido_excluido)
    return db.session.execute(consulta).all()
