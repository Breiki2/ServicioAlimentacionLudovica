from core.database import BaseModel
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

class Estado(BaseModel):
    __tablename__ = 'estados'

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)