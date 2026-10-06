from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

class Personal(BaseModel, TimestampMixin, SoftDeleteMixin):
    __tablename__ = 'personal'

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)
    apellido: Mapped[str] = mapped_column(String(50), nullable=False)