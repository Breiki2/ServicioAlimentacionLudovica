from datetime import datetime

from flask import Flask
from flask import render_template
from flask import session
from .handlers.register_error_handlers import register_error_handlers
from .config import config
from .controllers import register_blueprints

import core.database as db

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

    db.init_app(app)

    register_error_handlers(app)

    register_blueprints(app)

    @app.route('/')
    def home():
        return render_template('home.html')

    @app.cli.command("reset-db")
    def reset_db():
        db.reset_db()
        print("Database reiniciada.")

    return app
