"""Registro de Blueprints de la API JSON."""

from web.api.configuracion import bp as configuracion_api_bp


def register_api_blueprints(api_bp):
    """Registra los blueprints JSON sobre el blueprint padre de la API."""
    api_bp.register_blueprint(configuracion_api_bp)
