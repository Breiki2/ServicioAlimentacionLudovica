"""Servicios de autorización y rechazo de pedidos."""

import logging
from datetime import datetime

from core.database import db
from core.authorizations import queries
from core.models import Autorizacion


_LOGGER = logging.getLogger(__name__)


def rechazar_pedido(request_id, usuario):
    """Marca un pedido como rechazado y conserva el detalle de cada solicitud.

    Devuelve 404 cuando el pedido no existe, 409 si ya fue autorizado o no
    está confirmado, y 200 al registrar el rechazo.
    """
    pedido = queries.obtener_pedido_activo(request_id)
    if pedido is None:
        return {"error": "El pedido no existe."}, 404

    estado_actual = (pedido.Estado.nombre or "").strip().casefold()
    if estado_actual == "autorizado" or queries.pedido_tiene_autorizaciones_positivas(
        pedido.id
    ):
        return {"error": "No se puede rechazar un pedido ya autorizado."}, 409
    if estado_actual == "rechazado":
        return {"error": "El pedido ya fue rechazado."}, 409
    if estado_actual != "confirmado":
        return {"error": "Solo se pueden rechazar pedidos confirmados."}, 409

    estado_rechazado = queries.obtener_estado_por_nombre("rechazado")
    if estado_rechazado is None:
        return {"error": "No está configurado el estado Rechazado."}, 500

    try:
        pedido.estado_id = estado_rechazado.id
        solicitudes = queries.listar_solicitudes_activas(pedido.id)
        fecha_rechazo = datetime.now()
        for solicitud in solicitudes:
            autorizacion = queries.obtener_ultima_autorizacion(solicitud.id)
            if autorizacion is None:
                autorizacion = Autorizacion(solicitud_id=solicitud.id)
                db.session.add(autorizacion)
            autorizacion.autorizada = False
            autorizacion.fecha_autorizacion = fecha_rechazo
            autorizacion.user_id = usuario.id

        db.session.commit()
        return {
            "message": "Pedido rechazado correctamente.",
            "pedido": {"id": pedido.id, "estado": estado_rechazado.nombre},
        }, 200
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al rechazar el pedido %s", request_id)
        return {"error": "Ocurrió un error interno al rechazar el pedido."}, 500
