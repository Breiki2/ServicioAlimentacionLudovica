"""Modelo de solicitudes nominadas."""

from typing import TYPE_CHECKING

from core.database import BaseModel, SoftDeleteMixin
from sqlalchemy import Boolean, ForeignKey, Index, Integer, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from core.models.entrega import Entrega
    from core.models.pedido import Pedido
    from core.models.personal import Personal
    from core.models.tipo_comida import TipoComida
    from core.models.tipo_menu import TipoMenu


class Solicitud(BaseModel, SoftDeleteMixin):
    """Persona, comida, menu y condicion dentro de un pedido."""

    __tablename__ = "solicitudes"
    __table_args__ = (
        Index(
            "uq_solicitud_pedido_persona_comida_activa",
            "pedido_id",
            "personal_id",
            "tipo_comida_id",
            unique=True,
            postgresql_where=text("fecha_eliminacion is NULL"),
            sqlite_where=text("fecha_eliminacion is NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pedido_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("pedidos.id"), nullable=False
    )
    pedido: Mapped["Pedido"] = relationship()
    personal_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("personal.id"), nullable=False
    )
    personal: Mapped["Personal"] = relationship()
    tipo_comida_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tipos_comida.id"), nullable=False
    )
    tipo_comida: Mapped["TipoComida"] = relationship()
    entrega_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("entregas.id"), nullable=True
    )
    entrega: Mapped["Entrega | None"] = relationship(back_populates="solicitudes")
    tipo_menu_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tipos_menu.id"), nullable=False
    )
    tipo_menu: Mapped["TipoMenu"] = relationship()
    estado: Mapped[bool | None] = mapped_column(
        Boolean().evaluates_none(), nullable=True, default=False
    )
