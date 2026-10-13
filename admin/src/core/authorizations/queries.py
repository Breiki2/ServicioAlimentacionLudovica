"""Consultas de persistencia para el flujo de autorizaciones."""

from sqlalchemy import func, select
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
