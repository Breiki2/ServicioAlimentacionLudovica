"""Endpoints JSON para la gestión de cupos."""

from flask import Blueprint, g, jsonify, request

from core.constants import (
    ROL_SERVICIO_ALIMENTACION,
)
from core.cupos import services
from core.cupos.validators import validar_filtros_api
from core.personal.validators import validar_id_recurso
from web.api_decorators import ROLES_OPERATIVOS, roles_required


bp = Blueprint("cupos", __name__, url_prefix="/quotas")


@bp.get("")
@roles_required(*ROLES_OPERATIVOS)
def index():
    """Lista cupos respetando el alcance del Jefe de Servicio."""
    filtros, errores = validar_filtros_api(request.args)
    if errores:
        return jsonify({"error": "Filtros inválidos.", "errores": errores}), 400
    resultado, error, status = services.obtener_listado_cupos(
        filtros, g.current_user
    )
    if error:
        return jsonify({"error": error}), status
    return jsonify(resultado), status


@bp.post("")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def create_quota():
    """Crea un cupo para un sector activo y una comida."""
    cupo, errores, status = services.crear_cupo(request.get_json(silent=True))
    if errores:
        return jsonify({"error": "No se pudo crear el cupo.", "errores": errores}), status
    return jsonify({"success": True, "cupo": services.serializar_cupo(cupo)}), status


@bp.put("/<int:cupo_id>")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def update_quota(cupo_id):
    """Modifica un cupo para Servicio de Alimentación."""
    if not validar_id_recurso(cupo_id):
        return jsonify({"error": "El identificador de cupo no es válido."}), 400

    cupo, errores, status = services.modificar_cupo(
        cupo_id, request.get_json(silent=True)
    )
    if errores:
        return jsonify({"error": "No se pudo modificar el cupo.", "errores": errores}), status
    return jsonify(services.serializar_cupo(cupo)), status


@bp.get("/<int:cupo_id>")
@roles_required(*ROLES_OPERATIVOS)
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
