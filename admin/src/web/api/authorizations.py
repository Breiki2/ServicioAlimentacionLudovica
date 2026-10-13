"""Endpoints JSON para gestionar autorizaciones de pedidos."""

from flask import Blueprint, g, jsonify, request

from core.authorizations.services import (
    autorizar_pedido,
    obtener_detalle_pedido_autorizacion,
    rechazar_pedido,
)
from core.constants import ROL_SERVICIO_ALIMENTACION
from web.api_decorators import roles_required


authorization_bp = Blueprint("authorizations", __name__, url_prefix="/authorizations")


@authorization_bp.get("/<int:request_id>")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def get_authorization_detail(request_id):
    """Devuelve el detalle del pedido para la pantalla de autorización."""
    resultado, status = obtener_detalle_pedido_autorizacion(request_id)
    return jsonify(resultado), status


@authorization_bp.put("/<int:request_id>")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def update_authorization(request_id):
    """Registra las decisiones nominadas para las solicitudes de un pedido."""
    resultado, status = autorizar_pedido(
        request_id,
        request.get_json(silent=True),
        g.current_user,
    )
    return jsonify(resultado), status


@authorization_bp.post("/<int:request_id>/reject")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def reject_request(request_id):
    """Rechaza un pedido y registra el rechazo de sus solicitudes."""
    resultado, status = rechazar_pedido(request_id, g.current_user)
    return jsonify(resultado), status
