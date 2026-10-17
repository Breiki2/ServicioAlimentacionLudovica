"""Modelo de sectores del hospital."""

from core.database import BaseModel, TimestampMixin, SoftDeleteMixin
from core.models.jefe_sector import jefes_sector
from sqlalchemy import Boolean, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Sector(BaseModel, TimestampMixin, SoftDeleteMixin):
    """Sector o servicio del hospital.

    Tiene nombre único entre los no eliminados, estado activo/inactivo y cero o
    más Jefes de Servicio asociados.
    """

    __tablename__ = 'sectores'

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)
    descripcion: Mapped[str] = mapped_column(String(255), nullable=False)
    # True = Activo, False = Inactivo
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # usuarios con rol Jefe de Servicio responsables del sector
    jefes: Mapped[list["User"]] = relationship(secondary=jefes_sector)


# exige unicidad del nombre, sin distinguir mayúsculas, para los registros que NO están borrados.
# Se define fuera de la clase porque indexa una expresión (lower(nombre)) sobre la columna ya mapeada.
Index(
    'uq_sector_nombre_activo',
    func.lower(Sector.nombre),
    unique=True,
    postgresql_where=text("fecha_eliminacion is NULL"),
    sqlite_where=text("fecha_eliminacion is NULL")
)
