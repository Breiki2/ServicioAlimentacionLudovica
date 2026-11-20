"""Registro de Blueprints de la API JSON."""

from flask import Blueprint
from web.api.auth import bp as auth_api_bp
from web.api.configuracion import bp as configuracion_api_bp
from web.api.sectores import bp as sectores_api_bp
from web.api.personal import personal_bp as personal_api_bp
from web.api.catalogos import bp as catalogos_api_bp
from web.api.pedidos import pedidos_bp
from web.api.authorizations import authorization_bp, authorization_dates_bp
from web.api.cupos import bp as cupos_api_bp
from web.api.resumenes import resumenes_bp
from web.api.comidas_autorizadas import (
    bp as comidas_autorizadas_api_bp,
    kiosk_meals_bp,
)
from web.api.entregas import bp as entregas_api_bp
from web.api.resident_lunches import bp as resident_lunches_api_bp
from web.api.health import bp as health_api_bp

# Blueprint padre de la API JSON (lo consume Vue.js en Etapa 2).
# El url_prefix "/api" se hereda por todos los blueprints hijos.
api_bp = Blueprint("api", __name__, url_prefix="/api")
api_bp.register_blueprint(auth_api_bp)
api_bp.register_blueprint(configuracion_api_bp)
api_bp.register_blueprint(sectores_api_bp)
api_bp.register_blueprint(personal_api_bp)
api_bp.register_blueprint(catalogos_api_bp)
api_bp.register_blueprint(pedidos_bp)
api_bp.register_blueprint(authorization_bp)
api_bp.register_blueprint(authorization_dates_bp)
api_bp.register_blueprint(cupos_api_bp)
api_bp.register_blueprint(resumenes_bp)
api_bp.register_blueprint(comidas_autorizadas_api_bp)
api_bp.register_blueprint(kiosk_meals_bp)
api_bp.register_blueprint(entregas_api_bp)
api_bp.register_blueprint(resident_lunches_api_bp)
api_bp.register_blueprint(health_api_bp)


def register_api_blueprints(app):
    """Registra el blueprint de la API en la aplicación."""
    app.register_blueprint(api_bp)
