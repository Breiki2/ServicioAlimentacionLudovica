"""Application factory de la aplicación Flask."""

from datetime import datetime
import os

import click
from flask import Flask, render_template, session
from flask_session import Session
from flask_cors import CORS
from sqlalchemy.exc import OperationalError
from web.controllers import register_blueprints
from web.api import register_api_blueprints
from web.hooks import register_hooks
from web.mantenimiento import register_mantenimiento
from .handlers.register_error_handlers import register_error_handlers
from .config import ENV_LOADED, ENV_PATH, config

import core.database as db


def _error_conexion_bd() -> click.ClickException:
    """Construye un error CLI claro cuando PostgreSQL no esta disponible."""

    return click.ClickException(
        "No se pudo conectar a PostgreSQL. Verifica que la base este levantada "
        "y que DB_HOST, DB_PORT, DB_USER, DB_PASSWORD y DB_NAME sean correctos."
    )


def create_app(env=None, static_folder="../../static"):
    """Crea y configura la aplicación Flask.

    Registra sesiones del lado del servidor, CORS de la API, base de datos,
    manejadores de errores, Blueprints HTML y API, hooks, modo mantenimiento y
    los comandos de CLI.

    Args:
        env (str | None): Entorno de configuración; por defecto, FLASK_ENV o
            "development".
        static_folder (str): Carpeta de archivos estáticos.

    Returns:
        Flask: La aplicación configurada.

    Raises:
        ValueError: Si en producción SECRET_KEY tiene menos de 32 bytes.
    """

    if env is None:
        env = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__, static_folder=static_folder)

    app.config.from_object(config[env])

    # debug de configuración y variables de entorno para printear en consola:

    secret_val = app.config.get("SECRET_KEY")
    secret_bytes = len(secret_val.encode("utf-8")) if isinstance(secret_val, str) else 0
    print(
        f"[CONFIG] env={env!r} FLASK_ENV={os.environ.get('FLASK_ENV')!r} "
        f"dotenv_file={ENV_PATH.exists()} dotenv_loaded={ENV_LOADED} | "
        f"CORS_ORIGINS={app.config.get('CORS_ORIGINS')!r} "
        f"CORS_SUPPORTS_CREDENTIALS={app.config.get('CORS_SUPPORTS_CREDENTIALS')!r} | "
        f"GOOGLE_CLIENT_ID={app.config.get('GOOGLE_CLIENT_ID')!r} | "
        f"SECRET_KEY_env={'set' if os.environ.get('SECRET_KEY') else 'unset'} "
        f".ENV_SECRET_KEY_env={'set' if os.environ.get('.ENV_SECRET_KEY') else 'unset'} "
        f"active_secret_bytes={secret_bytes} | "
        f"DATABASE_URL={'set' if os.environ.get('DATABASE_URL') else 'unset'}",
        flush=True,
    )

    if env == "production":
        secret = app.config.get("SECRET_KEY")
        if not isinstance(secret, str) or len(secret.encode("utf-8")) < 32:
            raise ValueError(
                "En producción SECRET_KEY debe tener al menos 32 bytes."
            )

    # session de flask_session.
    # reemplaza el motor de sesiones interno de flask por este para guardar los datos en el servidor
    Session(app)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=app.config["CORS_SUPPORTS_CREDENTIALS"],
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

    # crear tablas BD
    try:
        with app.app_context():
            db.ensure_created()
    except OperationalError as error:
        raise _error_conexion_bd() from error

    register_error_handlers(app)

    register_blueprints(app)
    register_api_blueprints(app)

    register_hooks(app)
    register_mantenimiento(app)

    @app.route("/")
    def home():
        """Muestra la página de inicio de la administración."""
        return render_template("home.html")

    @app.cli.command("reset-db")
    def reset_db():
        """Comando `reset-db`: borra y vuelve a crear todas las tablas."""
        try:
            db.reset_db()
        except OperationalError as error:
            raise _error_conexion_bd() from error
        print("Database reiniciada.")

    @app.cli.command("seed-db")
    def seed_db():
        """Comando `seed-db`: carga los datos iniciales sin duplicar los
        existentes.
        """
        from core.seed import seed_database

        print("Iniciando carga del seed...", flush=True)
        try:
            created = seed_database()
        except OperationalError as error:
            raise _error_conexion_bd() from error
        print(f"Seed completado: {created} registros nuevos.")
        print("Usuario demo: demo@example.com / demo1234")

    return app
