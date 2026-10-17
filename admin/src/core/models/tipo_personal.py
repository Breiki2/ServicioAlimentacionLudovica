"""Modelo del catálogo de tipos de personal."""

from core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

class TipoPersonal(BaseModel):
    """Tipo de personal: Residente o Personal Fijo."""
    __tablename__ = "tipos_personal"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)