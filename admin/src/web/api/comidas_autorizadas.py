"""Endpoints JSON para consultar comidas autorizadas antes de entregarlas."""

from flask import Blueprint, Response, g, jsonify, request

from core.comidas_autorizadas.services import (
    listar_comidas_autorizadas,
    listar_comidas_kiosco,
    obtener_comidas_autorizadas_persona,
)
from core.comidas_autorizadas.validators import (
    validar_fecha_comidas_persona,
    validar_filtros_comidas_autorizadas,
    validar_filtros_kiosco,
)
from core.constants import ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION
from core.authorizations.exportaciones import generar_csv, validar_filtros_exportacion
from core.personal.validators import validar_id_recurso
from web.api_decorators import roles_required

bp = Blueprint(
    "comidas_autorizadas", __name__, url_prefix="/authorized-meals"
)
kiosk_meals_bp = Blueprint(
    "kiosk_meals", __name__, url_prefix="/kiosk-meals"
)


@bp.get("")
@roles_required(ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION)
def index_comidas_autorizadas():
    """Lista personas autorizadas por fecha, DNI, nombre, sector o comida."""
    if "formato" in request.args:
        if g.current_user.rol.nombre != ROL_SERVICIO_ALIMENTACION:
            return jsonify({"error": "No tenés permisos para exportar."}), 403
        if request.args["formato"] != "csv":
            return jsonify({"error": "Formato inválido.", "errores": {"formato": "Usá csv."}}), 400
        filtros, errores = validar_filtros_exportacion(request.args)
        if errores:
            return jsonify({"error": "Filtros inválidos.", "errores": errores}), 400
        contenido = generar_csv(filtros, detalle=True)
        return Response("\ufeff" + contenido, mimetype="text/csv", headers={"Content-Disposition": 'attachment; filename="autorizados.csv"'})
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


@kiosk_meals_bp.get("")
@roles_required(ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION)
def index_comidas_kiosco():
    """Lista todas las solicitudes del kiosco filtrables por estado modular."""
    filtros, errores = validar_filtros_kiosco(request.args)
    if errores:
        return (
            jsonify({"error": "Filtros inválidos.", "errores": errores}),
            400,
        )
    resultado, status = listar_comidas_kiosco(filtros)
    return jsonify(resultado), status
