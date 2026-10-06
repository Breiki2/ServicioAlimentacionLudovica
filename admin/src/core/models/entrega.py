from core.database import BaseModel
from sqlalchemy import String, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
  # Ajusta el import al archivo de Usuario

class Entrega(BaseModel):
    __tablename__ = 'permisos'

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            default=func.now(),
            nullable=False
        )
    personal_id: Mapped[int] = mapped_column(ForeignKey("personal.id"), nullable=False)
    personal: Mapped["Personal"] = relationship()
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"), nullable=False)
    usuario: Mapped["User"] = relationship()



