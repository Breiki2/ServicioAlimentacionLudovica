from sqlalchemy import select

from core.database import db
from core.models.personal import Personal
from core.models.tipo_menu import TipoMenu
from core.models.tipo_personal import TipoPersonal

def find_personal_by_id(personal_id: int) -> Personal | None:
    """Busca un personal por su ID en la DB. Devuelve None si no se encuentra."""
    return db.session.get(Personal ,personal_id)


def get_personal_by_dni(dni):
    """Busca una persona no eliminada por DNI.

    Args:
        dni (int): DNI a buscar.

    Returns:
        Personal | None: La persona encontrada o None si no existe.
    """
    stmt = select(Personal).where(
        Personal.dni == dni,
        Personal.fecha_eliminacion.is_(None),
    )
    return db.session.scalars(stmt).first()


def get_tipo_personal_by_id(tipo_personal_id):
    """Busca un tipo de personal por id.

    Args:
        tipo_personal_id (int): Id del tipo de personal.

    Returns:
        TipoPersonal | None: El tipo encontrado o None si no existe.
    """
    return db.session.get(TipoPersonal, tipo_personal_id)


def get_tipo_menu_by_id(tipo_menu_id):
    """Busca un tipo de menú por id.

    Args:
        tipo_menu_id (int): Id del tipo de menú.

    Returns:
        TipoMenu | None: El tipo encontrado o None si no existe.
    """
    return db.session.get(TipoMenu, tipo_menu_id)
