"""Endpoint para generar almuerzos de residentes."""

from flask import Blueprint, g, jsonify, request

from core.constants import ROL_SERVICIO_ALIMENTACION
from core.resident_lunches.services import generar
from web.api_decorators import roles_required

bp = Blueprint("resident_lunches", __name__, url_prefix="/resident-lunches")


@bp.post("")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def generar_almuerzos():
    """Autoriza almuerzos de residentes para el período solicitado."""
    resultado, status = generar(request.get_json(silent=True), g.current_user)
    return jsonify(resultado), status
