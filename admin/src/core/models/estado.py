"""Modelo del catálogo de estados de pedido."""

from core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

class Estado(BaseModel):
    """Estado de un pedido: Confirmado, Autorizado o Rechazado."""
    __tablename__ = 'estados'

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)