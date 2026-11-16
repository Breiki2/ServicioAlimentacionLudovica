"""Endpoints JSON de los catálogos de las tres interfaces operativas."""

from flask import Blueprint, jsonify

from core.catalogos import services
from web.api_decorators import ROLES_OPERATIVOS, roles_required

bp = Blueprint("catalogos", __name__)


@bp.get("/menu-types")
@roles_required(*ROLES_OPERATIVOS)
def menu_types():
    """Devuelve todos los tipos de menú a un usuario operativo."""
    return jsonify(services.obtener_tipos_menu()), 200


@bp.get("/personnel-types")
@roles_required(*ROLES_OPERATIVOS)
def personnel_types():
    """Devuelve todos los tipos de personal a un usuario operativo."""
    return jsonify(services.obtener_tipos_personal()), 200


@bp.get("/meal-types")
@roles_required(*ROLES_OPERATIVOS)
def meal_types():
    """Devuelve el catálogo de comidas a los roles operativos."""
    return jsonify(services.obtener_tipos_comida()), 200
