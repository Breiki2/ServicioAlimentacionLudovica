from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
from sqlalchemy import ForeignKey, String, Column, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.sector import Sector


class Pedido(BaseModel, SoftDeleteMixin, TimestampMixin):
    __tablename__ = 'pedido'

    id = Column(Integer, primary_key=True)

    fecha_pedido:Mapped[DateTime]= Column(DateTime)

    sector_id: Mapped[int]= Column(Integer, ForeignKey('sector.id'), nullable=False)
    Sector: Mapped[Sector] = relationship( back_populates="sector")

    usuario_id: Mapped[int]= Column(Integer, ForeignKey('usuario.id'), nullable=False)
    Usuario: Mapped[Usuario] = relationship( back_populates="usuario")

    tipo_comida_id: Mapped[int]= Column(Integer, ForeignKey('tipo_comida.id'), nullable=False)
    tipo_comida: Mapped[tipo_comida] = relationship(back_populates="tipo_comida")

    estado_id: Mapped[int]= Column(Integer, ForeignKey('estado.id'), nullable=False)
    Estado: Mapped[Estado] = relationship("Estado")
