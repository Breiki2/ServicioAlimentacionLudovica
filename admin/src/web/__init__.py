from datetime import datetime
import os

from flask import Flask, render_template, session
from flask_session import Session
from flask_cors import CORS
from .handlers.register_error_handlers import register_error_handlers
from .config import config
from web.controllers import api_bp

import core.database as db

def create_app(env=None, static_folder="../../static"):

    if env is None:
        env = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__, static_folder=static_folder)

    app.config.from_object(config[env])

    # session de flask_session.
    # reemplaza el motor de sesiones interno de flask por este para guardar los datos en el servidor
    Session(app)

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": app.config["CORS_ORIGINS"]
            }
        },
        supports_credentials=app.config["CORS_SUPPORTS_CREDENTIALS"]
    )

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
    with app.app_context():
        db.ensure_created()

    register_error_handlers(app)

    # Registro de Blueprints API JSON
    app.register_blueprint(api_bp)

    @app.route('/')
    def home():
        return render_template('home.html')

    @app.cli.command("reset-db")
    def reset_db():
        db.reset_db()
        print("Database reiniciada.")

    @app.cli.command("seed-db")
    def seed_db():
        from core.seed import seed_database

        created = seed_database()
        print(f"Seed completado: {created} registros nuevos.")
        print("Usuario demo: demo@example.com / demo1234")

    return app
