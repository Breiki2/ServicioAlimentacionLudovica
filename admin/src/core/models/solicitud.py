from core.database import BaseModel
from sqlalchemy import ForeignKey, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Solicitud(BaseModel):
    __tablename__ = 'solicitudes'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    pedido_id: Mapped[int]= mapped_column(Integer, ForeignKey('pedidos.id'), nullable=False)
    pedido: Mapped["Pedido"]= relationship()

    personal_id: Mapped[int]= mapped_column(Integer, ForeignKey('personal.id'), nullable=False)
    personal: Mapped["Personal"]= relationship()

    entrega_id: Mapped[int]= mapped_column(Integer, ForeignKey('entregas.id'), nullable=True)
    entrega: Mapped["Entrega"]= relationship(back_populates="solicitudes")
    

    tipo_menu_id: Mapped[int] = mapped_column(Integer, ForeignKey('tipos_menu.id'))
    tipo_menu: Mapped["TipoMenu"]= relationship()

    estado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    """" estado: False == regular, si hay cupo disponible. True == excepcion, no hay cupo disponible"""
