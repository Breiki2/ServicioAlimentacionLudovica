"""Lecturas de revocaciones e identidad de autenticación."""

from core.database import db
from core.models.token_revocado import TokenRevocado


def token_esta_revocado(jti):
    """Comprueba si el identificador del token fue revocado en la base."""
    return db.session.get(TokenRevocado, jti) is not None
