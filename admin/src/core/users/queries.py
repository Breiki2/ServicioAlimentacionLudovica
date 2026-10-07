from core.database import db
from core.models.user import User

def find_user_by_id(user_id: int) -> User | None:
    """Busca un usuario por su ID en la DB. Devuelve None si no se encuentra."""
    return db.session.get(User,user_id)

