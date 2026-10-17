"""Modelo de roles de usuario."""

from core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

class Rol(BaseModel):
    """Rol de un usuario: Administrador, Jefe de Servicio, Servicio de
    Alimentación o Sector Comedor.
    """

    __tablename__ = 'roles'

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)