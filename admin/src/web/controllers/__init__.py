"""Registro centralizado de Blueprints de la aplicación."""

from flask import Blueprint
from web.controllers.users import users_bp
from web.controllers.personal import personal_bp
from web.controllers.sectores import bp as sectores_bp
from web.controllers.personal import personal_bp

# Blueprint padre de la API JSON (lo consume Vue.js en Etapa 2).
# El url_prefix "/api" se hereda por todos los blueprints hijos.
api_bp = Blueprint("api", __name__, url_prefix="/api")
api_bp.register_blueprint(auth_bp)         # se activa cuando el compañero pushee auth
api_bp.register_blueprint(users_bp)
api_bp.register_blueprint(sectores_bp)
api_bp.register_blueprint(personal_bp)
