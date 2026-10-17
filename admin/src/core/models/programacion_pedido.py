"""Modelo de programaciones periódicas de pedidos."""

from datetime import date

from core.database import BaseModel, CreationTimestampMixin
from sqlalchemy import CheckConstraint, Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship


class ProgramacionPedido(BaseModel, CreationTimestampMixin):
    """Representa una programación que agrupa pedidos por fecha y comida."""

    __tablename__ = "programaciones_pedidos"
    __table_args__ = (
        CheckConstraint(
            "periodicidad IN ('diaria', 'semanal', 'mensual')",
            name="ck_programaciones_pedidos_periodicidad",
        ),
        CheckConstraint(
            "fecha_inicio <= fecha_fin",
            name="ck_programaciones_pedidos_rango_fechas",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    periodicidad: Mapped[str] = mapped_column(String(10), nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date] = mapped_column(Date, nullable=False)

    sector_id: Mapped[int] = mapped_column(
        ForeignKey("sectores.id"), nullable=False
    )
    sector: Mapped["Sector"] = relationship()

    usuario_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    usuario: Mapped["User"] = relationship()

    pedidos: Mapped[list["Pedido"]] = relationship(back_populates="programacion")