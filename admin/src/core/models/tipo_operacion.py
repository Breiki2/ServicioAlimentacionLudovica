"""Modelo del catálogo de tipos de operación."""

from core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

class TipoOperacion(BaseModel):
    """Tipo de operación registrada en el historial."""
    __tablename__ = "tipos_operacion"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
