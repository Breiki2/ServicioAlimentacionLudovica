"""Modelo del personal del hospital."""

from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Personal(BaseModel, TimestampMixin, SoftDeleteMixin):
    """Persona que puede recibir comidas.

    Tiene DNI único entre los registros no eliminados, tipo de personal, menú
    predeterminado y, si es Personal Fijo, un único sector (los Residentes no
    tienen sector).
    """
    __tablename__ = 'personal'

    id: Mapped[int]= mapped_column(primary_key=True)
    dni: Mapped[int] = mapped_column(Integer, nullable=False)
    nombre: Mapped[str]= mapped_column(String(50), nullable=False)
    apellido: Mapped[str]= mapped_column(String(50), nullable=False)
    # True = Activo, False = Inactivo
    estado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    tipo_personal_id:Mapped[int]= mapped_column(ForeignKey('tipos_personal.id'), nullable=False)
    tipo_personal:Mapped["TipoPersonal"]=  relationship()

    tipo_menu_id:Mapped[int]= mapped_column(ForeignKey('tipos_menu.id'), nullable=False)
    tipo_menu:Mapped["TipoMenu"]= relationship()

    # El Personal Fijo tiene un único sector; el Residente no tiene sector.
    sector_id:Mapped[int | None]= mapped_column(ForeignKey('sectores.id'), nullable=True)
    sector:Mapped["Sector | None"]= relationship()

    # exige unicidad del DNI para los registros que NO están borrados:
    __table_args__ = (
        Index(
            'uq_personal_dni_activo',
            'dni',
            unique=True,
            postgresql_where=text("fecha_eliminacion is NULL"),
            sqlite_where=text("fecha_eliminacion is NULL")
        ),
    )
