"""Registro centralizado de Blueprints de la aplicacion."""

from web.controllers.auth import bp as auth_web_bp
from web.controllers.configuracion import bp as configuracion_bp
from web.controllers.personal_admin import bp as personal_admin_bp

def register_blueprints(app):
    """Registra los blueprints HTML y JSON de la aplicacion."""
    app.register_blueprint(auth_web_bp)
    app.register_blueprint(personal_admin_bp)
    app.register_blueprint(configuracion_bp)
