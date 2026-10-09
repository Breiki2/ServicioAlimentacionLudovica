from datetime import timedelta
import os
from dotenv import load_dotenv
from cachelib import FileSystemCache

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'mysecretkey')
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    CORS_SUPPORTS_CREDENTIALS = os.getenv("CORS_SUPPORTS_CREDENTIALS", "false").lower() == "true"
    TESTING = False
    DEBUG = False

    SESSION_TYPE = 'cachelib'

    # cada sesión es un archivo en flask_session/ con un máximo de 500
    SESSION_CACHELIB = FileSystemCache(
        cache_dir='flask_session', threshold=500
    )
    # para que la cookie no muera al cerrar el navegador
    SESSION_PERMANENT = True

    # duración de la sesión
    PERMANENT_SESSION_LIFETIME = timedelta(hours=1)

    # para que js no pueda leer la cookie (protección ante XSS)
    SESSION_COOKIE_HTTPONLY = True

    # no se envía la cookie desde formularios de otros sitios (anti CSRF)
    SESSION_COOKIE_SAMESITE = 'Lax'

class DevelopmentConfig(Config):
    DEBUG = True
    DB_USER = os.environ.get('DB_USER', 'user')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'password')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '5432')
    DB_NAME = os.environ.get('DB_NAME', 'my_database')
    SQLALCHEMY_ENGINES = {
        'default': f'postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    }

class ProductionConfig(Config):
    SQLALCHEMY_ENGINES = {
        'default': os.environ.get('DATABASE_URL')
    }

class TestingConfig(Config):
    TESTING = True

config = {
    'development': DevelopmentConfig, 
    'production': ProductionConfig,
    'testing' : TestingConfig
}