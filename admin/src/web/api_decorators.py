"""Autenticación Bearer y permisos de la API operativa, sin sesiones HTML."""

from functools import wraps

from flask import current_app, g, jsonify, request

from core.auth.services import verificar_token_api
from core.constants import (
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)

ROLES_OPERATIVOS = (
    ROL_JEFE_SERVICIO,
    ROL_SERVICIO_ALIMENTACION,
    ROL_SECTOR_COMEDOR,
)


def autenticar_peticion_api():
    """Valida el token una vez por petición y carga el usuario vigente en g."""
    if getattr(g, "current_user", None) is not None:
        return None
    partes = request.headers.get("Authorization", "").split()
    if len(partes) != 2 or partes[0].lower() != "bearer":
        return (
            jsonify(
                {
                    "error": "No autenticado.",
                    "description": "Se requiere un token Bearer.",
                }
            ),
            401,
        )
    usuario = verificar_token_api(partes[1], current_app.config["SECRET_KEY"])
    if usuario is None:
        return jsonify({"error": "Token inválido o expirado."}), 401
    if usuario.rol.nombre not in ROLES_OPERATIVOS:
        return (
            jsonify({"error": "El rol no tiene acceso a la API operativa."}),
            403,
        )
    g.current_user = usuario
    g.api_token = partes[1]
    return None


def token_required(view):
    """Exige Bearer; una cookie de sesión nunca sustituye al token."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        """Ejecuta la vista solo si la petición trae un token Bearer válido."""
        error = autenticar_peticion_api()
        if error is not None:
            return error
        return view(*args, **kwargs)

    return wrapped


def roles_required(*roles):
    """Verifica autenticación y rol vigente antes de ejecutar el endpoint."""

    def decorate(view):
        """Envuelve la vista con la verificación de token y de rol."""
        @wraps(view)
        @token_required
        def wrapped(*args, **kwargs):
            """Responde 403 si el rol del usuario autenticado no está
            permitido.
            """
            if g.current_user.rol.nombre not in roles:
                return (
                    jsonify({"error": "No autorizado para esta operación."}),
                    403,
                )
            return view(*args, **kwargs)

        return wrapped

    return decorate
