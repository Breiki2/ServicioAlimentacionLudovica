from core.database import db
from core.models.personal import Personal

def find_personal_by_id(personal_id: int) -> Personal | None:
    """Busca un personal por su ID en la DB. Devuelve None si no se encuentra."""
    return db.session.get(Personal ,personal_id)