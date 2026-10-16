from datetime import timedelta
import os
import secrets
from dotenv import load_dotenv
from cachelib import FileSystemCache
from sqlalchemy.engine import URL
from pathlib import Path

# Ruta base de admin/ (funciona en tu PC local y en /home/grupo23/app/current/admin)
admin_dir = Path(__file__).resolve().parents[2]
candidate_paths = [
    admin_dir / ".env",                       # admin/.env (local y en current/admin)
    admin_dir.parent / ".env",                # /home/grupo23/app/current/.env
    Path("/home/grupo23/app/.env"),           # /home/grupo23/app/.env
    Path("/home/grupo23/.env"),               # /home/grupo23/.env
    Path("/home/grupo23/data/.env"),          # por si la cátedra realmente usó esa ruta
]
loaded_path = None
for path in candidate_paths:
    if path.is_file():
        load_dotenv(path)
        loaded_path = str(path)
        print(loaded_path, flush=True)
        break
    else:
        load_dotenv()
        

class Config:
    # En desarrollo, una clave aleatoria evita un secreto público de respaldo.
    # Para conservar sesiones/tokens entre reinicios, definir SECRET_KEY estable.
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(
        ","
    )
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
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SESSION_COOKIE_SECURE = True
    SQLALCHEMY_ENGINES = {"default": os.environ.get("DATABASE_URL")}


class TestingConfig(Config):
    SECRET_KEY = "clave-exclusiva-para-pruebas-de-ludovica-2026"
    TESTING = True
    SQLALCHEMY_ENGINES = {"default": "sqlite+pysqlite:///:memory:"}


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
