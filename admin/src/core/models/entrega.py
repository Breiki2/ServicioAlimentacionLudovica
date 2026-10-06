from core.database import BaseModel
from sqlalchemy import DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

class Entrega(BaseModel):
    __tablename__ = 'entregas'

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            default=func.now(),
            nullable=False
        )
    personal_id: Mapped[int] = mapped_column(ForeignKey("personal.id"), nullable=False)
    personal: Mapped["Personal"] = relationship()

    usuario_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    usuario: Mapped["User"] = relationship()

    solicitudes: Mapped[list["Solicitud"]] = relationship(back_populates="entrega")

