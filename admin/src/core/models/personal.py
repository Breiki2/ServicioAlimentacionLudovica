from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.tipo_menu import Tipo_menu


class Personal(BaseModel, TimestampMixin, SoftDeleteMixin):
    __tablename__ = 'personal'

    id: Mapped[int]= mapped_column(primary_key=True)
    nombre: Mapped[str]= mapped_column(String(50), nullable=False)
    apellido: Mapped[str]= mapped_column(String(50), nullable=False)

    tipo_personal_id:Mapped[int]= mapped_column(ForeignKey('personal.id'), nullable=False)
    tipo_personal:Mapped[Tipo_personal]=  relationship("tipo_personal")

    tipo_menu_id:Mapped[int]= mapped_column(ForeignKey('personal.id'), nullable=False)
    tipo_menu:Mapped[Tipo_menu]= relationship("tipo_menu")
    

