"""Configuración de la aplicación por entorno."""

from datetime import timedelta
import os
import secrets
from dotenv import load_dotenv
from cachelib import FileSystemCache
from sqlalchemy.engine import URL
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
ENV_LOADED = load_dotenv(ENV_PATH)

class Config:
    """Configuración común: secreto, CORS y sesiones del lado del servidor."""
    # En desarrollo, una clave aleatoria evita un secreto público de respaldo.
    # Para conservar sesiones/tokens entre reinicios, definir SECRET_KEY estable.
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(48)
    GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    CORS_ORIGINS = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,https://grupo23.proyecto2026.linti.unlp.edu.ar",
    ).split(",")
    CORS_SUPPORTS_CREDENTIALS = (
        os.getenv("CORS_SUPPORTS_CREDENTIALS", "false").lower() == "true"
    )
    TESTING = False
    DEBUG = False

    SESSION_TYPE = "cachelib"

    # cada sesión es un archivo en flask_session/ con un máximo de 500
    SESSION_CACHELIB = FileSystemCache(
        cache_dir="flask_session", threshold=500
    )
    # para que la cookie no muera al cerrar el navegador
    SESSION_PERMANENT = True

    # duración de la sesión
    PERMANENT_SESSION_LIFETIME = timedelta(hours=1)

    # para que js no pueda leer la cookie (protección ante XSS)
    SESSION_COOKIE_HTTPONLY = True

    # no se envía la cookie desde formularios de otros sitios (anti CSRF)
    SESSION_COOKIE_SAMESITE = "Lax"


class DevelopmentConfig(Config):
    """Configuración de desarrollo: modo debug y PostgreSQL local según
    variables de entorno.
    """
    DEBUG = True
    DB_USER = os.environ.get("DB_USER", "user")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "password")
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = os.environ.get("DB_PORT", "5432")
    DB_NAME = os.environ.get("DB_NAME", "my_database")
    DB_CONNECT_TIMEOUT = os.environ.get("DB_CONNECT_TIMEOUT", "5")
    SQLALCHEMY_ENGINES = {
        "default": URL.create(
            "postgresql+psycopg",
            username=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=int(DB_PORT),
            database=DB_NAME,
            query={"connect_timeout": DB_CONNECT_TIMEOUT},
        )
    }


class ProductionConfig(Config):
    """Configuración de producción: cookies seguras y base de datos de
    DATABASE_URL.
    Las variables de entorno deben tener el prefijo ".ENV_".
    """
    SECRET_KEY = os.environ.get(".ENV_SECRET_KEY")
    CORS_ORIGINS = os.environ.get(".ENV_CORS_ORIGINS", "").split(",")
    GOOGLE_CLIENT_ID = os.environ.get(".ENV_GOOGLE_CLIENT_ID", "").strip()
    SESSION_COOKIE_SECURE = True
    SQLALCHEMY_ENGINES = {"default": os.environ.get("DATABASE_URL")}


class TestingConfig(Config):
    """Configuración de pruebas: SQLite en memoria y secreto fijo."""
    SECRET_KEY = "clave-exclusiva-para-pruebas-de-ludovica-2026"
    TESTING = True
    SQLALCHEMY_ENGINES = {"default": "sqlite+pysqlite:///:memory:"}


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}

print(
    f"[ENV_INIT] dotenv_path={str(ENV_PATH)!r} exists={ENV_PATH.exists()} loaded={ENV_LOADED} | "
    f"FLASK_ENV={os.environ.get('FLASK_ENV')!r} | "
    f"CORS_ORIGINS={Config.CORS_ORIGINS!r} | "
    f"GOOGLE_CLIENT_ID={Config.GOOGLE_CLIENT_ID!r} | "
    f"SECRET_KEY={'set' if os.environ.get('SECRET_KEY') else 'unset'} "
    f".ENV_SECRET_KEY={'set' if os.environ.get('.ENV_SECRET_KEY') else 'unset'} | "
    f"DATABASE_URL={'set' if os.environ.get('DATABASE_URL') else 'unset'}",
    flush=True,
)
