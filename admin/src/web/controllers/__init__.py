"""Registro centralizado de Blueprints de la aplicacion."""

from flask import Blueprint
from web.api import register_api_blueprints
from web.controllers.auth import auth_bp
from web.controllers.configuracion import bp as configuracion_bp
from web.controllers.personal import personal_bp
from web.controllers.personal_admin import bp as personal_admin_bp
from web.controllers.sectores import bp as sectores_bp
from web.controllers.users import users_bp


# Blueprint padre de la API JSON (lo consume Vue.js en Etapa 2).
# El url_prefix "/api" se hereda por todos los blueprints hijos.
api_bp = Blueprint("api", __name__, url_prefix="/api")
api_bp.register_blueprint(auth_bp)
api_bp.register_blueprint(users_bp)
api_bp.register_blueprint(sectores_bp)
api_bp.register_blueprint(personal_bp)
register_api_blueprints(api_bp)


def register_blueprints(app):
    """Registra los blueprints HTML y JSON de la aplicacion."""
    app.register_blueprint(api_bp)
    app.register_blueprint(personal_admin_bp)
    app.register_blueprint(configuracion_bp)
