from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
from sqlalchemy import ForeignKey, String, Column, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.personal import Personal
from models.solicitud import Solicitud


class Tipo_menu(BaseModel):
    __tablename__ = 'tipo_menu'

    id: Mapped[int] = Column(Integer, primary_key=True)

    personal_id: Mapped[int] = Column(Integer, ForeignKey('personal.id'), nullable=False)
    Personal: Mapped[Personal] = relationship(back_populates="tipo_menu")

    solicitud_id: Mapped[int] = Column(Integer, ForeignKey('solicitud.id'), nullable=False)
    solicitud: Mapped[Solicitud] = relationship("Solicitud")
