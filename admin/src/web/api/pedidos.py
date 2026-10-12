"""Endpoints JSON para la creación y gestión de pedidos."""

from flask import Blueprint, g, jsonify, request

from core.constants import ROL_JEFE_SERVICIO
from core.pedidos.services import crear_pedido
from web.api_decorators import roles_required


pedidos_bp = Blueprint("pedidos", __name__, url_prefix="/requests")


@pedidos_bp.post("")
@roles_required(ROL_JEFE_SERVICIO)
def create_pedido():
    """Crea una programación para el sector del Jefe autenticado."""
    datos = request.get_json(silent=True)
    resultado, status = crear_pedido(datos, g.current_user)
    return jsonify(resultado), status

