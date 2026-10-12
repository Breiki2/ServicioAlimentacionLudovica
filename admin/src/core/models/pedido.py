from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
from sqlalchemy import ForeignKey, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Pedido(BaseModel, SoftDeleteMixin, TimestampMixin):
    __tablename__ = 'pedidos'

    id: Mapped[int] = mapped_column(primary_key=True)

    fecha_pedido: Mapped[DateTime] = mapped_column(DateTime)

    programacion_id: Mapped[int | None] = mapped_column(
        ForeignKey("programaciones_pedidos.id"), nullable=True
    )
    programacion: Mapped["ProgramacionPedido | None"] = relationship(
        back_populates="pedidos"
    )

    sector_id: Mapped[int] = mapped_column(Integer, ForeignKey('sectores.id'), nullable=False)
    Sector: Mapped["Sector"] = relationship()

    usuario_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    Usuario: Mapped["User"] = relationship()

    tipo_comida_id: Mapped[int] = mapped_column(Integer, ForeignKey('tipos_comida.id'), nullable=False)
    tipo_comida: Mapped["TipoComida"] = relationship()

    estado_id: Mapped[int] = mapped_column(Integer, ForeignKey('estados.id'), nullable=False)
    Estado: Mapped["Estado"] = relationship()
