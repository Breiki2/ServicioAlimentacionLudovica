from web.controllers.sectores import bp as sectores_bp


def register_blueprints(app):
    """Registra los Blueprints de la aplicación HTML.

    Args:
        app (Flask): La instancia de la aplicación Flask.
    """
    app.register_blueprint(sectores_bp)
