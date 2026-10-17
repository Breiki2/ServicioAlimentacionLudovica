"""Modelo del historial de operaciones."""

from core.database import BaseModel, CreationTimestampMixin
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Operacion(BaseModel, CreationTimestampMixin):
    """Registro de una operación realizada por un usuario, con su tipo y fecha
    de creación.
    """
    __tablename__ = "operaciones"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    user: Mapped["User"] = relationship()

    tipo_operacion_id: Mapped[int] = mapped_column(
        ForeignKey("tipos_operacion.id"), nullable=False
    )
    tipo_operacion: Mapped["TipoOperacion"] = relationship()
