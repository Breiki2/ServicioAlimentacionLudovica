"""Modelo del catálogo de tipos de menú."""

from core.database import BaseModel
from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column


class TipoMenu(BaseModel):
    """Modelo para la clasificación y catálogo de tipos de menú."""

    __tablename__ = "tipos_menu"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    # True = Activo, False = Inactivo
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
