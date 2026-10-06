from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
from sqlalchemy import ForeignKey, String, Column, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models.personal import Personal
from core.models.tipo_menu import Tipo_menu
from core.models.pedido import Pedido


class Solicitud(BaseModel):
    __tablename__ = 'solicitudes'

    id: Mapped[int] = Column(Integer, primary_key=True)

    pedido_id: Mapped[int]= Column(Integer, ForeignKey('pedido.id'), nullable=False)
    pedido: Mapped[Pedido]= relationship( back_populates="solicitud")

    personal_id: Mapped[int]= Column(Integer, ForeignKey('personal.id'), nullable=False)
    personal: Mapped[Personal]= relationship( back_populates="solicitud")

    tipo_menu_id: Mapped[int] = Column(Integer, ForeignKey('tipo_menu.id'))
    tipo_menu: Mapped[Tipo_menu]= relationship("Tipo_menu")
