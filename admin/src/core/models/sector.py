from core.database import BaseModel, TimestampMixin, SoftDeleteMixin
from sqlalchemy import Index, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Sector(BaseModel, TimestampMixin, SoftDeleteMixin):

    __tablename__ = 'sectores'

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)
    descripcion: Mapped[str] = mapped_column(String(255), nullable=True)

    personal: Mapped[list["Personal"]] = relationship(back_populates="sector")

    # exige unicidad para los registros que NO están borrados:
    __table_args__ = (
        Index(
            'uq_sector_nombre_activo', 
            'nombre', 
            unique=True, 
            postgresql_where=text("fecha_eliminacion is NULL"),
            sqlite_where=text("fecha_eliminacion is NULL")
        ),
    )