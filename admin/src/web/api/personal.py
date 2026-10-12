"""API JSON de personal con identidad Bearer y permisos operativos."""

from flask import Blueprint, g, jsonify, request

from core.auth.services import serializar_usuario_api
from core.constants import ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION
from core.personal import services
from core.personal.validators import (
    validar_filtros_personal,
    validar_id_recurso,
)
from web.api_decorators import ROLES_OPERATIVOS, roles_required

personal_bp = Blueprint("personal", __name__, url_prefix="/personnel")
ROLES_GESTION = (ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION)


@personal_bp.get("")
@roles_required(*ROLES_OPERATIVOS)
def index_personal():
    """Lista personal; el servicio fuerza el sector del Jefe desde la base."""
    filtros, errores = validar_filtros_personal(request.args)
    if errores:
        return (
            jsonify({"error": "Filtros inválidos.", "errores": errores}),
            400,
        )
    pagina = filtros.pop("pagina")
    resultado = services.obtener_listado_personal(
        filtros,
        usuario_actual=serializar_usuario_api(g.current_user),
        pagina=pagina,
    )
    return jsonify(resultado), 200


@personal_bp.get("/<int:personal_id>")
@roles_required(*ROLES_OPERATIVOS)
def show_personal(personal_id):
    """Devuelve una ficha respetando el alcance del usuario autenticado."""
    if not validar_id_recurso(personal_id):
        return (
            jsonify({"error": "El identificador de personal no es válido."}),
            400,
        )
    persona, error, status = services.obtener_personal_visible(
        personal_id,
        serializar_usuario_api(g.current_user),
    )
    if error:
        return jsonify({"error": error}), status
    return jsonify(services.serializar_personal(persona)), 200


@personal_bp.post("")
@roles_required(*ROLES_GESTION)
def create_personal_route():
    """Crea personal fijo para el Jefe o fijo/residente para Alimentación."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({"error": "El cuerpo debe ser un objeto JSON."}), 400
    persona, errores, status = services.crear_personal_operativo(
        datos,
        serializar_usuario_api(g.current_user),
    )
    if errores:
        return (
            jsonify(
                {
                    "error": "No se pudo registrar a la persona.",
                    "errores": errores,
                }
            ),
            status,
        )
    return (
        jsonify(
            {
                "success": True,
                "personal": services.serializar_personal(persona),
            }
        ),
        status,
    )


@personal_bp.put("/<int:personal_id>")
@roles_required(*ROLES_GESTION)
def update_personal_route(personal_id):
    """Modifica la ficha; las restricciones de sector y residente viven en core."""
    if not validar_id_recurso(personal_id):
        return (
            jsonify({"error": "El identificador de personal no es válido."}),
            400,
        )
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({"error": "El cuerpo debe ser un objeto JSON."}), 400
    persona, errores, status = services.modificar_personal(
        personal_id,
        datos,
        serializar_usuario_api(g.current_user),
    )
    if errores:
        return (
            jsonify(
                {
                    "error": "No se pudo modificar a la persona.",
                    "errores": errores,
                }
            ),
            status,
        )
    return (
        jsonify(
            {
                "success": True,
                "personal": services.serializar_personal(persona),
            }
        ),
        status,
    )


@personal_bp.delete("/<int:personal_id>")
@roles_required(*ROLES_GESTION)
def soft_delete_personal_route(personal_id):
    """Retira o desactiva la ficha conservando el historial según el servicio."""
    if not validar_id_recurso(personal_id):
        return (
            jsonify({"error": "El identificador de personal no es válido."}),
            400,
        )
    success, message, status = services.soft_delete_personal(
        personal_id,
        serializar_usuario_api(g.current_user),
    )
    if not success:
        return jsonify({"error": message}), status
    return jsonify({"success": True, "message": message}), status
