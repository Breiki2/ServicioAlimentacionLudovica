"""Endpoints JSON para consultar resúmenes del circuito de comidas."""

from flask import Blueprint, Response, g, jsonify, request

from core.constants import ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION
from core.authorizations.exportaciones import generar_csv, obtener_totales, validar_filtros_exportacion
from core.resumenes.services import generar_csv_resumen, obtener_resumen_comidas
from core.resumenes.validators import validar_filtros_resumen
from web.api_decorators import roles_required

resumenes_bp = Blueprint("resumenes", __name__, url_prefix="/summaries")


@resumenes_bp.get("/reports")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def resumen_reportes():
    """Devuelve los tres totales para tablas, gráficos y exportación."""
    return _responder_resumen("reports")


@resumenes_bp.get("/indicators")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def resumen_indicadores():
    """Compara condiciones, autorizaciones y entregas con diferencias."""
    return _responder_resumen("indicators")


@resumenes_bp.get("/deliveries")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def resumen_entregas():
    """Compara comidas autorizadas y entregadas con los mismos filtros."""
    return _responder_resumen("deliveries")


@resumenes_bp.get("/authorizations")
@roles_required(ROL_SERVICIO_ALIMENTACION)
def resumen_autorizaciones():
    """Compara comidas pedidas y autorizadas con los mismos filtros."""
    if request.args.get("agrupamiento") == "sector_comida_menu" or (
        "formato" in request.args and "agrupamiento" not in request.args
    ):
        if "formato" in request.args and request.args["formato"] != "csv":
            return jsonify({"error": "Formato inválido.", "errores": {"formato": "Usá csv."}}), 400
        filtros, errores = validar_filtros_exportacion(request.args)
        if errores:
            return jsonify({"error": "Filtros inválidos.", "errores": errores}), 400
        if "formato" not in request.args:
            return jsonify({"agrupamiento": "sector_comida_menu", "grupos": obtener_totales(filtros)}), 200
        contenido = generar_csv(filtros, detalle=False)
        return Response("\ufeff" + contenido, mimetype="text/csv", headers={"Content-Disposition": 'attachment; filename="totales-autorizados.csv"'})
    return _responder_resumen("authorizations")


@resumenes_bp.get("/requests")
@roles_required(ROL_SERVICIO_ALIMENTACION, ROL_JEFE_SERVICIO)
def resumen_pedidos():
    """Resume comidas pedidas respetando el sector del Jefe autenticado."""
    return _responder_resumen("requests")


def _responder_resumen(tipo):
    """Valida los filtros y traduce el resultado del resumen a HTTP."""
    if "formato" in request.args and g.current_user.rol.nombre != ROL_SERVICIO_ALIMENTACION:
        return jsonify({"error": "Solo Servicio de Alimentación puede exportar."}), 403
    filtros, errores = validar_filtros_resumen(request.args, indicadores=tipo == "indicators")
    if errores:
        return (
            jsonify({"error": "Filtros inválidos.", "errores": errores}),
            400,
        )
    resultado, status = obtener_resumen_comidas(filtros, g.current_user, tipo)
    if status == 200 and request.args.get("formato") == "csv":
        return Response(
            "\ufeff" + generar_csv_resumen(resultado), mimetype="text/csv",
            headers={"Content-Disposition": 'attachment; filename="reporte-comidas.csv"'},
        )
    return jsonify(resultado), status
