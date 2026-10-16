"""Consultas JSON de sectores; la gestión HTML está en controllers.sectores."""

from flask import Blueprint, g, jsonify, request

from core.auth.services import serializar_usuario_api
from core.constants import (
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.personal import services as personal_services
from core.personal.validators import (
    validar_filtros_personal,
    validar_id_recurso,
)
from core.sectores import services
from core.sectores.validators import validar_filtros_api
from web.api_decorators import ROLES_OPERATIVOS, roles_required

bp = Blueprint("sectores", __name__, url_prefix="/sectors")


@bp.get("")
@roles_required(ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR)
def index():
    """Lista sectores activos por defecto con paginación configurada."""
    filtros, errores = validar_filtros_api(request.args)
    if errores:
        return (
            jsonify({"error": "Filtros inválidos.", "errores": errores}),
            400,
        )
    resultado = services.obtener_listado_sectores(filtros)
    resultado["sectores"] = [
        services.serializar_sector(s) for s in resultado["sectores"]
    ]
    return jsonify(resultado), 200


@bp.get("/<int:sector_id>")
@roles_required(ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR)
def show(sector_id):
    """Consulta un sector incluso si está inactivo, conservando su trazabilidad."""
    if not validar_id_recurso(sector_id):
        return (
            jsonify({"error": "El identificador de sector no es válido."}),
            400,
        )
    sector = services.obtener_sector(sector_id)
    if sector is None:
        return jsonify({"error": "El sector no existe."}), 404
    return jsonify(services.serializar_sector(sector)), 200


@bp.get("/<int:sector_id>/personnel")
@roles_required(*ROLES_OPERATIVOS)
def personnel(sector_id):
    """Consulta personal activo del sector; el Jefe solo accede al propio."""
    if not validar_id_recurso(sector_id):
        return (
            jsonify({"error": "El identificador de sector no es válido."}),
            400,
        )
    usuario = g.current_user
    if (
        usuario.rol.nombre == ROL_JEFE_SERVICIO
        and serializar_usuario_api(usuario)["sector_id"] != sector_id
    ):
        return (
            jsonify({"error": "Solo podés consultar tu propio sector."}),
            403,
        )
    if services.obtener_sector(sector_id) is None:
        return jsonify({"error": "El sector no existe."}), 404
    filtros, errores = validar_filtros_personal(request.args)
    if errores:
        return (
            jsonify({"error": "Filtros inválidos.", "errores": errores}),
            400,
        )
    filtros.update(sector_id=sector_id, activo=True)
    pagina = filtros.pop("pagina")
    resultado = personal_services.obtener_personal_sector(
        filtros, pagina=pagina
    )
    return jsonify(resultado), 200
