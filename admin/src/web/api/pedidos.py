"""Endpoints JSON para la creación y gestión de pedidos."""

from flask import Blueprint, g, jsonify, request

from core.constants import ROL_JEFE_SERVICIO
from core.pedidos.services import (
    crear_pedido,
    modificar_pedido,
    obtener_detalle_pedido,
    obtener_pedidos,
    delete_pedido,
)
from core.pedidos.validators import (
    validar_alcance_eliminacion,
    validar_filtros_pedidos,
)
from web.api_decorators import roles_required


pedidos_bp = Blueprint("pedidos", __name__, url_prefix="/requests")


@pedidos_bp.post("")
@roles_required(ROL_JEFE_SERVICIO)
def create_pedido():
    """Crea una programación para el sector del Jefe autenticado."""
    datos = request.get_json(silent=True)
    resultado, status = crear_pedido(datos, g.current_user)
    return jsonify(resultado), status


@pedidos_bp.get("")
@roles_required(ROL_JEFE_SERVICIO)
def get_pedidos():
    """Lista pedidos filtrados del sector asociado al Jefe autenticado."""
    filtros, errores = validar_filtros_pedidos(request.args)
    if errores:
        return jsonify({"error": "Filtros inválidos.", "errores": errores}), 400
    pagina = filtros.pop("pagina")
    resultado, status = obtener_pedidos(g.current_user, filtros, pagina)
    return jsonify(resultado), status


@pedidos_bp.get("/<int:request_id>")
@roles_required(ROL_JEFE_SERVICIO)
def get_pedido(request_id):
    """Devuelve el detalle de un pedido del sector del Jefe autenticado."""
    resultado, status = obtener_detalle_pedido(request_id, g.current_user)
    return jsonify(resultado), status


@pedidos_bp.put("/<int:request_id>")
@roles_required(ROL_JEFE_SERVICIO)
def update_pedido(request_id):
    """Reemplaza la lista completa de personas del pedido del propio sector."""
    resultado, status = modificar_pedido(
        request_id, request.get_json(silent=True), g.current_user
    )
    return jsonify(resultado), status


@pedidos_bp.delete("/<int:request_id>")
@roles_required(ROL_JEFE_SERVICIO)
def soft_delete_pedido(request_id):
    """Elimina un pedido (o su serie) del sector del Jefe autenticado."""
    alcance, errores = validar_alcance_eliminacion(request.args)
    if errores:
        return jsonify({"error": "Datos invalidos.", "errores": errores}), 400
    resultado, status = delete_pedido(request_id, g.current_user, alcance)
    return jsonify(resultado), status
