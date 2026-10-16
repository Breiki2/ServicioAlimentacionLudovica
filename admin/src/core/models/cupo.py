from core.database import BaseModel
from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Cupo(BaseModel):
    __tablename__ = 'cupos'

    __table_args__ = (
        UniqueConstraint(
            'sector_id', 'tipo_comida_id', name='uq_cupo_sector_comida'
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)

    sector_id: Mapped[int] = mapped_column(Integer, ForeignKey('sectores.id'), nullable=False)
    Sector: Mapped["Sector"] = relationship()

    tipo_comida_id: Mapped[int] = mapped_column(Integer, ForeignKey('tipos_comida.id'), nullable=False)
    tipo_comida: Mapped["TipoComida"] = relationship()
