"""Modelo de pedidos agrupados por sector y fecha."""

from datetime import date

from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
from sqlalchemy import Date, ForeignKey, Index, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Pedido(BaseModel, SoftDeleteMixin, TimestampMixin):
    """Pedido de un sector para una fecha."""

    __tablename__ = "pedidos"
    __table_args__ = (
        Index(
            "uq_pedido_sector_fecha_activo",
            "sector_id",
            "fecha_pedido",
            unique=True,
            postgresql_where=text("fecha_eliminacion is NULL"),
            sqlite_where=text("fecha_eliminacion is NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha_pedido: Mapped[date] = mapped_column(Date, nullable=False)

    programacion_id: Mapped[int | None] = mapped_column(
        ForeignKey("programaciones_pedidos.id"), nullable=True
    )
    programacion: Mapped["ProgramacionPedido | None"] = relationship(
        back_populates="pedidos"
    )

    sector_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sectores.id"), nullable=False
    )
    Sector: Mapped["Sector"] = relationship()

    usuario_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    Usuario: Mapped["User"] = relationship()

    estado_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("estados.id"), nullable=False
    )
    Estado: Mapped["Estado"] = relationship()

    # Motivo obligatorio que informa el Servicio de Alimentación al rechazar.
    motivo_rechazo: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
