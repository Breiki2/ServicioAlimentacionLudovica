from functools import wraps
from flask import g, jsonify, request, current_app
from core.auth.services import verificar_token_api  # Función que decodifica y valida expiración


def token_required(view):
    """Protege un endpoint verificando el token Bearer del usuario."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        scheme, _, token = auth_header.partition(" ")

        if scheme.lower() != "bearer" or not token:
            return jsonify({
                "error": "No autenticado",
                "description": "Se requiere un token Bearer en la cabecera Authorization."
            }), 401

        # Valida firma, vigencia y expiración
        user = verificar_token_api(token, current_app.config["SECRET_KEY"])
        if not user:
            return jsonify({
                "error": "Token inválido o expirado",
                "description": "El token proporcionado no es válido o ha expirado."
            }), 401

        # Guarda el usuario autenticado en el contexto global de la petición (g)
        # para que el endpoint pueda consultar su rol, id y sector:
        g.current_user = user

        return view(*args, **kwargs)

    return wrapped