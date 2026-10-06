from core.database import BaseModel
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

class TipoMenu(BaseModel):
    __tablename__ = 'tipos_menu'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)
