"""Endpoints JSON para registrar entregas de comidas autorizadas."""

from flask import Blueprint, g, jsonify, request

from core.constants import ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION
from core.entregas.services import obtener_resumen_entregas, registrar_entrega
from core.entregas.validators import (
    validar_entrega,
    validar_filtros_resumen_entregas,
)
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


@bp.get("/summary")
@roles_required(ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION)
def get_resumen_entregas():
    """Retorna el resumen de entregas autorizadas vs entregadas discriminadas por comida y menú."""
    filtros, errores = validar_filtros_resumen_entregas(request.args)
    if errores:
        return (
            jsonify({"error": "Filtros inválidos.", "errores": errores}),
            400,
        )
    resultado, status = obtener_resumen_entregas(filtros)
    return jsonify(resultado), status
