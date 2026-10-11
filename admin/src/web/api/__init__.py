"""Registro de Blueprints de la API JSON."""

from flask import Blueprint
from web.api.auth import bp as auth_api_bp
from web.api.configuracion import bp as configuracion_api_bp
from web.api.sectores import bp as sectores_api_bp
from web.api.users import users_bp as users_api_bp
from web.api.personal import personal_bp as personal_api_bp

# Blueprint padre de la API JSON (lo consume Vue.js en Etapa 2).
# El url_prefix "/api" se hereda por todos los blueprints hijos.
api_bp = Blueprint("api", __name__, url_prefix="/api")

def register_api_blueprints(app):
    """Registra los blueprints JSON sobre el blueprint padre de la API."""
    api_bp.register_blueprint(auth_api_bp)
    api_bp.register_blueprint(configuracion_api_bp)
    api_bp.register_blueprint(users_api_bp)
    api_bp.register_blueprint(sectores_api_bp)
    api_bp.register_blueprint(personal_api_bp)
    app.register_blueprint(api_bp)
