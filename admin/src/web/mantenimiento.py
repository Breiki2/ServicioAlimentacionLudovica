"""Bloqueo de la API mientras el sistema está en modo mantenimiento."""

from flask import g, jsonify, request

from core.configuracion import services
from core.constants import ROL_ADMINISTRADOR

PREFIJO_API = "/api"
# Siguen disponibles en mantenimiento: la sesión y la lectura del mensaje.
RUTAS_LIBRES = ("/api/configuration", "/api/health")
PREFIJOS_LIBRES = ("/api/auth/",)

MSG_SISTEMA_EN_MANTENIMIENTO = "El sistema se encuentra en mantenimiento."


def es_ruta_bloqueable(ruta: str, usuario: dict | None) -> bool:
    """Indica si una ruta debe bloquearse cuando el modo mantenimiento está activo.

    Solo se bloquea la API para usuarios autenticados que no son
    Administradores. Sin token válido no se bloquea, para responder
    401 antes que cualquier otra regla.

    Args:
        ruta (str): Path del request.
        usuario (dict | None): Identidad validada a partir del token Bearer.

    Returns:
        bool: True si corresponde responder con el mensaje de mantenimiento.
    """
    es_api = ruta == PREFIJO_API or ruta.startswith(PREFIJO_API + "/")
    if not es_api:
        return False
    if ruta.rstrip("/") in RUTAS_LIBRES or ruta.startswith(PREFIJOS_LIBRES):
        return False
    if not usuario:
        return False
    return usuario.get("rol") != ROL_ADMINISTRADOR


def register_mantenimiento(app):
    """Registra el hook que bloquea la API durante el modo mantenimiento.

    Args:
        app (Flask): Aplicación a la que se agrega el hook.
    """

    @app.before_request
    def bloquear_api_en_mantenimiento():
        """Responde 503 con el mensaje configurado si el sistema está en mantenimiento."""
        usuario = getattr(g, "current_user", None)
        identidad = {"rol": usuario.rol.nombre} if usuario else None
        if not es_ruta_bloqueable(request.path, identidad):
            return None

        activo, mensaje = services.estado_mantenimiento()
        if not activo:
            return None

        return (
            jsonify(
                {"error": MSG_SISTEMA_EN_MANTENIMIENTO, "mensaje": mensaje}
            ),
            503,
        )
