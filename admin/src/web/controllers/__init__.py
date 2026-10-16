"""Registro centralizado de Blueprints de la aplicacion."""

from web.controllers.auth import bp as auth_web_bp
from web.controllers.configuracion import bp as configuracion_bp
from web.controllers.personal_admin import bp as personal_admin_bp
from web.controllers.users import bp as users_web_bp
from web.controllers.sectores import bp as sectores_web_bp
from web.controllers.tipos_menu import bp as tipos_menu_web_bp


def register_blueprints(app):
    """Registra los blueprints HTML de la aplicacion."""
    app.register_blueprint(auth_web_bp)
    app.register_blueprint(users_web_bp)
    app.register_blueprint(personal_admin_bp)
    app.register_blueprint(configuracion_bp)
    app.register_blueprint(sectores_web_bp)
    app.register_blueprint(tipos_menu_web_bp)
