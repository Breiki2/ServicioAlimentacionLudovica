"""Endpoints JSON para la gestión de cupos."""

from flask import Blueprint, jsonify, request

from core.constants import ROL_SERVICIO_ALIMENTACION
from core.cupos import services
from web.api_decorators import roles_required


bp = Blueprint("cupos", __name__, url_prefix="/quotas")


@bp.post("")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def create_quota():
    """Crea un cupo para un sector activo y una comida."""
    cupo, errores, status = services.crear_cupo(request.get_json(silent=True))
    if errores:
        return jsonify({"error": "No se pudo crear el cupo.", "errores": errores}), status
    return jsonify({"success": True, "cupo": services.serializar_cupo(cupo)}), status
