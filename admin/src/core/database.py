from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

db = SQLAlchemy()

def init_app(app):
    db.init_app(app)
    return db

class BaseModel(DeclarativeBase):
    """Base model class for all models in the application."""

    __abstract__ = True

def reset_db():
    """Reset the database by dropping all tables and recreating them."""
    
    # Importar models para que efectivamente se resetee la base de datos.
    
    BaseModel.metadata.drop_all(db.engine)
    BaseModel.metadata.create_all(db.engine)