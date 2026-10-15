"""Endpoints JSON para registrar entregas de comidas autorizadas."""

from flask import Blueprint, g, jsonify, request

from core.constants import ROL_SECTOR_COMEDOR
from core.entregas.services import registrar_entrega
from web.api_decorators import roles_required

bp = Blueprint("entregas", __name__, url_prefix="/deliveries")


@bp.post("")
@roles_required(ROL_SECTOR_COMEDOR)
def create_entrega():
    """Registra el retiro de comidas de una o varias personas."""
    resultado, status = registrar_entrega(
        request.get_json(silent=True), g.current_user
    )
    return jsonify(resultado), status
