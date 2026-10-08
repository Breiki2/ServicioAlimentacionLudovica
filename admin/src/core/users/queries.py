from core.database import db
from core.models.estado import Estado
from core.models.pedido import Pedido
from core.models.user import User
from sqlalchemy import func, select


def find_user_by_id(user_id: int) -> User | None:
    """Busca un usuario por su ID en la DB. Devuelve None si no se encuentra."""
    return db.session.get(User,user_id)

def find_user_by_email(email: str) -> User | None:
    """Busca un usuario por su email en la DB. Devuelve None si no se encuentra."""
    stmt = select(User).where(
        User.email == email.strip().lower(),
        User.fecha_eliminacion.is_(None)
    )
    return db.session.scalar(stmt)

def tiene_pedidos_pendientes(user_id: int) -> bool:
    """Verifica si el usuario tiene pedidos no eliminados en estado pendiente."""
    stmt = (
        select(Pedido.id)
        .join(Estado, Estado.id == Pedido.estado_id)
        .where(
            Pedido.usuario_id == user_id,
            func.lower(Estado.nombre).in_(["pendiente", "confirmado"]),
            Pedido.fecha_eliminacion.is_(None),
        )
    )
    return db.session.scalar(select(stmt.exists()))