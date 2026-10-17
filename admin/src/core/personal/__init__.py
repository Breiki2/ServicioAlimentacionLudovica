"""Fachada pública del dominio de personal."""

from core.personal.queries import find_personal_by_id, listar_personal, get_personal_by_dni_excluyendo_id
from core.personal.services import (
    crear_personal,
    importar_personal_csv,
    soft_delete_personal,
    obtener_listado_personal,
    modificar_personal,
)

__all__ = [
    "find_personal_by_id",
    "listar_personal",
    "get_personal_by_dni_excluyendo_id",
    "crear_personal",
    "importar_personal_csv",
    "soft_delete_personal",
    "obtener_listado_personal",
    "modificar_personal",
]

