"""Modelo de parametros generales del sistema."""

from core.database import BaseModel, TimestampMixin
from sqlalchemy import Boolean, CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column


class Configuracion(BaseModel, TimestampMixin):
    """Almacena los parametros generales compartidos por el sistema."""

    __tablename__ = "configuracion"

    __table_args__ = (
        CheckConstraint("id = 1", name="ck_configuracion_id_unico"),
        CheckConstraint(
            "elementos_por_pagina BETWEEN 1 AND 25",
            name="ck_configuracion_paginacion_rango",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    elementos_por_pagina: Mapped[int] = mapped_column(nullable=False, default=10)
    modo_mantenimiento: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )
    mensaje_mantenimiento: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        default="",
    )
