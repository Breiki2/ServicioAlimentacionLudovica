"""Modelo del catálogo de tipos de comida."""

from core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

class TipoComida(BaseModel):
    """Tipo de comida: Desayuno, Almuerzo, Merienda o Cena."""
    __tablename__ = 'tipos_comida'

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)
    