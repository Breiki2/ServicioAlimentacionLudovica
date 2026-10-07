from .error import *

def register_error_handlers(app):
    """Registra los manejadores de errores personalizados en la aplicación Flask.

    Args:
        app (Flask): La instancia de la aplicación Flask.
    """
    app.register_error_handler(404, not_found)
    app.register_error_handler(401, unauthorized)
    app.register_error_handler(403, forbidden)
    app.register_error_handler(500, internal_server_error)