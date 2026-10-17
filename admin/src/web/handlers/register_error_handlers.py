"""Registro de los manejadores de errores en la aplicación."""

from .error import *
from werkzeug.exceptions import HTTPException


def register_error_handlers(app):
    """Registra los manejadores de errores personalizados en la aplicación Flask.

    Args:
        app (Flask): La instancia de la aplicación Flask.
    """
    app.register_error_handler(404, not_found)
    app.register_error_handler(401, unauthorized)
    app.register_error_handler(403, forbidden)
    app.register_error_handler(500, internal_server_error)
    app.register_error_handler(400, bad_request)
    app.register_error_handler(405, method_not_allowed)
    app.register_error_handler(409, conflict)
    app.register_error_handler(415, unsupported_media_type)
    app.register_error_handler(HTTPException, http_exception)
