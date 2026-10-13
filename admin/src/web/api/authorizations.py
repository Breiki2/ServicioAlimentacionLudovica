"""Endpoints JSON para gestionar autorizaciones de pedidos."""

from flask import Blueprint, g, jsonify

from core.authorizations.services import rechazar_pedido
from core.constants import ROL_SERVICIO_ALIMENTACION
from web.api_decorators import roles_required


authorization_bp = Blueprint("authorizations", __name__, url_prefix="/authorizations")


@authorization_bp.post("/<int:request_id>/reject")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def reject_request(request_id):
    """Rechaza un pedido y registra el rechazo de sus solicitudes."""
    resultado, status = rechazar_pedido(request_id, g.current_user)
    return jsonify(resultado), status
