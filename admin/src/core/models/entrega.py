"""Modelo de entregas de comidas."""

from datetime import datetime

from core.database import BaseModel
from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Entrega(BaseModel):
    """Operacion de retiro que agrupa varias solicitudes autorizadas."""

    __tablename__ = "entregas"
    id: Mapped[int] = mapped_column(primary_key=True)
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=func.now(), nullable=False
    )
    personal_id: Mapped[int | None] = mapped_column(
        ForeignKey("personal.id"), nullable=True
    )
    personal: Mapped["Personal | None"] = relationship()
    responsable_dni: Mapped[str] = mapped_column(String(20), nullable=False)
    responsable_nombre: Mapped[str] = mapped_column(String(50), nullable=False)
    responsable_apellido: Mapped[str] = mapped_column(String(50), nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    usuario: Mapped["User"] = relationship()
    solicitudes: Mapped[list["Solicitud"]] = relationship(
        back_populates="entrega"
    )
