"""Endpoints JSON para la configuracion general."""

from flask import Blueprint, jsonify, session

from core.configuracion import services

bp = Blueprint("api_configuracion", __name__, url_prefix="/configuration")


@bp.get("")
def show():
    """Devuelve la configuracion general vigente."""
    if not session.get("user"):
        return jsonify({"error": "No autenticado."}), 401

    return jsonify(services.serializar_configuracion()), 200
