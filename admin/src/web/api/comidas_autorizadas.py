"""Endpoints JSON para consultar comidas autorizadas antes de entregarlas."""

from flask import Blueprint, jsonify, request

from core.comidas_autorizadas.services import (
    listar_comidas_autorizadas,
    obtener_comidas_autorizadas_persona,
)
from core.comidas_autorizadas.validators import (
    validar_fecha_comidas_persona,
    validar_filtros_comidas_autorizadas,
)
from core.constants import ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION
from core.personal.validators import validar_id_recurso
from web.api_decorators import roles_required

bp = Blueprint(
    "comidas_autorizadas", __name__, url_prefix="/authorized-meals"
)


@bp.get("")
@roles_required(ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION)
def index_comidas_autorizadas():
    """Lista personas autorizadas por fecha, DNI, nombre, sector o comida."""
    filtros, errores = validar_filtros_comidas_autorizadas(request.args)
    if errores:
        return (
            jsonify({"error": "Filtros inválidos.", "errores": errores}),
            400,
        )
    resultado, status = listar_comidas_autorizadas(filtros)
    return jsonify(resultado), status


@bp.get("/<int:person_id>")
@roles_required(ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION)
def show_comidas_autorizadas(person_id):
    """Devuelve las comidas autorizadas de una persona en una fecha."""
    if not validar_id_recurso(person_id):
        return (
            jsonify({"error": "El identificador de personal no es válido."}),
            400,
        )
    fecha, errores = validar_fecha_comidas_persona(request.args)
    if errores:
        return (
            jsonify({"error": "Filtros inválidos.", "errores": errores}),
            400,
        )
    resultado, status = obtener_comidas_autorizadas_persona(person_id, fecha)
    return jsonify(resultado), status
