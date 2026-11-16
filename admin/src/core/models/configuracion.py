"""Modelo de parametros generales del sistema."""

from core.database import BaseModel, TimestampMixin
from datetime import time

from sqlalchemy import Boolean, CheckConstraint, String, Time
from sqlalchemy.orm import Mapped, mapped_column


DEFAULT_HORARIOS_COMIDA = {
    "desayuno": (time(7, 0), time(9, 0)),
    "almuerzo": (time(12, 0), time(14, 0)),
    "merienda": (time(16, 0), time(18, 0)),
    "cena": (time(20, 0), time(22, 0)),
}
DEFAULT_HORA_CORTE = time(18, 0)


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
    hora_corte_pedidos: Mapped[time] = mapped_column(
        Time,
        nullable=False,
        default=DEFAULT_HORA_CORTE,
    )
    hora_inicio_desayuno: Mapped[time] = mapped_column(
        Time, nullable=False, default=DEFAULT_HORARIOS_COMIDA["desayuno"][0]
    )
    hora_fin_desayuno: Mapped[time] = mapped_column(
        Time, nullable=False, default=DEFAULT_HORARIOS_COMIDA["desayuno"][1]
    )
    hora_inicio_almuerzo: Mapped[time] = mapped_column(
        Time, nullable=False, default=DEFAULT_HORARIOS_COMIDA["almuerzo"][0]
    )
    hora_fin_almuerzo: Mapped[time] = mapped_column(
        Time, nullable=False, default=DEFAULT_HORARIOS_COMIDA["almuerzo"][1]
    )
    hora_inicio_merienda: Mapped[time] = mapped_column(
        Time, nullable=False, default=DEFAULT_HORARIOS_COMIDA["merienda"][0]
    )
    hora_fin_merienda: Mapped[time] = mapped_column(
        Time, nullable=False, default=DEFAULT_HORARIOS_COMIDA["merienda"][1]
    )
    hora_inicio_cena: Mapped[time] = mapped_column(
        Time, nullable=False, default=DEFAULT_HORARIOS_COMIDA["cena"][0]
    )
    hora_fin_cena: Mapped[time] = mapped_column(
        Time, nullable=False, default=DEFAULT_HORARIOS_COMIDA["cena"][1]
    )
