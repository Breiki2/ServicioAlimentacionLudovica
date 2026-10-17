"""Extensión de base de datos, modelo base y mixins comunes de los modelos."""

from datetime import datetime
from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

db = SQLAlchemy()

def init_app(app):
    """Inicializa la extensión de base de datos sobre la aplicación Flask.

    Args:
        app (Flask): Aplicación a configurar.

    Returns:
        SQLAlchemy: La extensión `db` ya asociada a la aplicación.
    """
    db.init_app(app)
    return db

class BaseModel(DeclarativeBase):
    """Base model class for all models in the application."""

    __abstract__ = True

# sólo fecha de creación para entidades que no se modifican, como por ejemplo los logs
class CreationTimestampMixin:
    """Aporta campo de fecha de creación a los modelos que hereden de esta clase."""

    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=func.now(),
        nullable=False
    )

# fecha de creación y modificación para entidades que se modifican, como por ejemplo los usuarios
class TimestampMixin:
    """Aporta campos de fecha de creación y modificación a los modelos que hereden de esta clase."""

    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=func.now(),
        nullable=False
    )
    fecha_modificacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

# aporta campo eliminado para entidades que se manejan con eliminación lógica
class SoftDeleteMixin:
    """Aporta campo y métodos de eliminación lógica a los modelos que hereden de esta clase."""

    fecha_eliminacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None
    )

    @property
    def is_deleted(self) -> bool:
        """
        Indica si el registro ha sido eliminado lógicamente.
        Returns:
            bool: True si el registro ha sido eliminado lógicamente, False en caso contrario.
        """
        return self.fecha_eliminacion is not None

    def delete(self) -> None:
        """
        Marca el registro como eliminado lógicamente estableciendo la fecha de eliminación.
        """
        self.fecha_eliminacion = func.now()

    def restore(self) -> None:
        """
        Restaura un registro eliminado lógicamente estableciendo la fecha de eliminación a None.
        """
        self.fecha_eliminacion = None

def ensure_created():
    """Crea las tablas registradas en el metadata si todavia no existen."""

    # Importar cada modelo para registrarlo en el metadata de SQLAlchemy.
    import core.models  # noqa: F401

    BaseModel.metadata.create_all(db.engine)

def reset_db():
    """Reset the database by dropping all tables and recreating them."""
    
    # Importar cada modelo para registrarlo en el metadata de SQLAlchemy.
    import core.models
    
    BaseModel.metadata.drop_all(db.engine)
    BaseModel.metadata.create_all(db.engine)
