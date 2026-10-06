from datetime import datetime
from core.database import BaseModel
from sqlalchemy import Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Autorizacion(BaseModel):
    __tablename__ = "autorizaciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    autorizada: Mapped[bool] = mapped_column(Boolean, nullable=False)
    fecha_autorizacion: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    solicitud_id: Mapped[int] = mapped_column(ForeignKey("solicitudes.id"), nullable=False)
    solicitud: Mapped["Solicitud"] = relationship()

    # user que autorizó la solicitud
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True)
    user: Mapped["User"] = relationship()
