from datetime import datetime

from flask import Flask
from flask import render_template
from flask import session
from web.handlers import error
from .config import config

def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)

    app.config.from_object(config[env])

    @app.context_processor
    def inject_layout_context():
        """Expone al layout base los datos comunes a todas las vistas.

        Returns:
            dict: `current_user`, el usuario autenticado guardado en la sesión
            (o None si no hay sesión), y `current_year` para el pie de página.
        """
        return {
            "current_user": session.get("user"),
            "current_year": datetime.now().year,
        }

    @app.route('/')
    def home():
        return render_template('home.html')

    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_server_error)

    return app
