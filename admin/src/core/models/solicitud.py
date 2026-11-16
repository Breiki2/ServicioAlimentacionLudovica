"""Modelo de solicitudes nominadas."""

from core.database import BaseModel, SoftDeleteMixin
from sqlalchemy import ForeignKey, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.models.entrega import Entrega
    from core.models.pedido import Pedido
    from core.models.personal import Personal
    from core.models.tipo_menu import TipoMenu

class Solicitud(BaseModel, SoftDeleteMixin):
    """Inclusión de una persona en un pedido.

    Conserva el menú copiado de la ficha al momento del pedido, la condición
    Regular/Excepción según el cupo y, cuando se retira, la entrega asociada.
    """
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

    estado: Mapped[bool | None] = mapped_column(Boolean().evaluates_none(), nullable=True, default=False)
    """" estado: False == regular, si hay cupo disponible. True == excepcion, no hay cupo disponible"""
