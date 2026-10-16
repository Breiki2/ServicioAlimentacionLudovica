"""Endpoints JSON para la configuracion general."""

from flask import Blueprint, jsonify

from core.configuracion import services
from web.api_decorators import ROLES_OPERATIVOS, roles_required

bp = Blueprint("api_configuracion", __name__, url_prefix="/configuration")


@bp.get("")
@roles_required(*ROLES_OPERATIVOS)
def show():
    """Devuelve la configuracion general vigente."""
    return jsonify(services.serializar_configuracion()), 200
