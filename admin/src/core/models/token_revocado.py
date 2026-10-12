"""Revocaciones persistentes de tokens, compartidas entre procesos Flask."""

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from core.database import BaseModel
from datetime import datetime


class TokenRevocado(BaseModel):
    """Conserva el identificador y la expiración de un JWT revocado."""

    __tablename__ = "tokens_revocados"

    jti: Mapped[str] = mapped_column(String(36), primary_key=True)
    expiracion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
