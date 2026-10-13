"""Endpoints JSON para la gestión de cupos."""

from flask import Blueprint, g, jsonify, request

from core.constants import (
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.cupos import services
from core.personal.validators import validar_id_recurso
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


@bp.get("/<int:cupo_id>")
@roles_required(
    ROL_SERVICIO_ALIMENTACION,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
)
def show_cupo(cupo_id):
    """Devuelve un cupo respetando el alcance del Jefe de Servicio."""
    if not validar_id_recurso(cupo_id):
        return jsonify({"error": "El identificador de cupo no es válido."}), 400

    cupo, error, status = services.obtener_cupo_visible(
        cupo_id, g.current_user
    )
    if error:
        return jsonify({"error": error}), status
    return jsonify(services.serializar_cupo(cupo)), 200
