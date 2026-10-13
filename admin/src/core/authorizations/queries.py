"""Consultas de persistencia para el flujo de autorizaciones."""

from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from core.database import db
from core.models import Autorizacion, Estado, Pedido, Solicitud


def obtener_pedido_activo(request_id):
    """Obtiene un pedido no eliminado junto con su estado actual."""
    consulta = (
        select(Pedido)
        .options(joinedload(Pedido.Estado))
        .where(
            Pedido.id == request_id,
            Pedido.fecha_eliminacion.is_(None),
        )
    )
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
