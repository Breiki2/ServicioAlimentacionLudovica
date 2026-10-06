from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Personal(BaseModel, TimestampMixin, SoftDeleteMixin):
    __tablename__ = 'personal'

    id: Mapped[int]= mapped_column(primary_key=True)
    nombre: Mapped[str]= mapped_column(String(50), nullable=False)
    apellido: Mapped[str]= mapped_column(String(50), nullable=False)

    tipo_personal_id:Mapped[int]= mapped_column(ForeignKey('tipos_personal.id'), nullable=False)
    tipo_personal:Mapped["TipoPersonal"]=  relationship()

    tipo_menu_id:Mapped[int]= mapped_column(ForeignKey('tipos_menu.id'), nullable=False)
    tipo_menu:Mapped["TipoMenu"]= relationship()

    sector_id:Mapped[int]= mapped_column(ForeignKey('sectores.id'), nullable=False)
    sector:Mapped["Sector"]= relationship()
    
