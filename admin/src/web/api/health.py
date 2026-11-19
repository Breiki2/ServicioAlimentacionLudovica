"""Endpoint público y mínimo para conocer el estado operativo de la API."""

from flask import Blueprint, jsonify

from core.configuracion import services

bp = Blueprint("api_health", __name__, url_prefix="/health")


@bp.get("")
def estado_api():
    """Devuelve si la API está activa o en mantenimiento."""
    activo, mensaje = services.estado_mantenimiento()
    if activo:
        return jsonify({"estado": "mantenimiento", "mensaje": mensaje}), 200
    return jsonify({"estado": "activo"}), 200
