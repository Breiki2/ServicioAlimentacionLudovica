"""Endpoints JSON para la configuracion general."""

from flask import Blueprint, jsonify

from core.configuracion import services

bp = Blueprint("api_configuracion", __name__, url_prefix="/configuration")


@bp.get("")
def show():
    """Devuelve la configuracion general vigente."""
    return jsonify(services.serializar_configuracion()), 200
