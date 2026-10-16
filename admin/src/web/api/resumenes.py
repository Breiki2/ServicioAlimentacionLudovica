"""Endpoints JSON para consultar resúmenes del circuito de comidas."""

from flask import Blueprint, g, jsonify, request

from core.constants import ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION
from core.resumenes.services import obtener_resumen_comidas
from core.resumenes.validators import validar_filtros_resumen
from web.api_decorators import roles_required

resumenes_bp = Blueprint("resumenes", __name__, url_prefix="/summaries")


@resumenes_bp.get("/deliveries")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def resumen_entregas():
    """Compara comidas autorizadas y entregadas con los mismos filtros."""
    return _responder_resumen("deliveries")


@resumenes_bp.get("/authorizations")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def resumen_autorizaciones():
    """Compara comidas pedidas y autorizadas con los mismos filtros."""
    return _responder_resumen("authorizations")


@resumenes_bp.get("/requests")
@roles_required(ROL_SERVICIO_ALIMENTACION, ROL_JEFE_SERVICIO)
def resumen_pedidos():
    """Resume comidas pedidas respetando el sector del Jefe autenticado."""
    return _responder_resumen("requests")


def _responder_resumen(tipo):
    """Valida los filtros y traduce el resultado del resumen a HTTP."""
    filtros, errores = validar_filtros_resumen(request.args)
    if errores:
        return (
            jsonify({"error": "Filtros inválidos.", "errores": errores}),
            400,
        )
    resultado, status = obtener_resumen_comidas(filtros, g.current_user, tipo)
    return jsonify(resultado), status
