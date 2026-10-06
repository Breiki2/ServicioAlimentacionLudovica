from core.database import BaseModel, CreationTimestampMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Operacion(BaseModel, CreationTimestampMixin):
    __tablename__ = "operaciones"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(nullable=False)
    user: Mapped["User"] = relationship()

    tipo_operacion_id: Mapped[int] = mapped_column(nullable=False)
    tipo_operacion: Mapped["TipoOperacion"] = relationship()