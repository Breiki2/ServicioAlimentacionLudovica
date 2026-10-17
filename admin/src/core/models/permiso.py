"""Modelo de permisos."""

from core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

class Permiso(BaseModel):
    """Permiso del sistema, identificado por su descripción."""
    __tablename__ = 'permisos'

    id: Mapped[int] = mapped_column(primary_key=True)
    descripcion: Mapped[str] = mapped_column(String(50), nullable=False)