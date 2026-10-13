"""Consultas de base de datos para tipos de menú."""

from sqlalchemy import func, select

from core.database import db
from core.models.personal import Personal
from core.models.solicitud import Solicitud
from core.models.tipo_menu import TipoMenu


def get_tipo_menu_by_id(tipo_menu_id: int) -> TipoMenu | None:
    """Obtiene un tipo de menú por su identificador primario."""
    return db.session.get(TipoMenu, tipo_menu_id)


def get_tipo_menu_by_nombre(
    nombre: str, excluir_id: int | None = None
) -> TipoMenu | None:
    """Busca un tipo de menú por coincidencia exacta de nombre (sin distinguir mayúsculas).

    Args:
        nombre (str): Nombre a buscar.
        excluir_id (int | None): Si se especifica, excluye ese ID (útil en edición).

    Returns:
        TipoMenu | None: Instancia encontrada o None.
    """
    stmt = select(TipoMenu).where(
        func.lower(TipoMenu.nombre) == func.lower(nombre.strip())
    )
    if excluir_id is not None:
        stmt = stmt.where(TipoMenu.id != excluir_id)
    return db.session.scalar(stmt)


def listar_tipos_menu(
    nombre: str = "",
    activo: bool | None = None,
    orden: str = "nombre",
    direccion: str = "asc",
    pagina: int = 1,
    por_pagina: int = 25,
) -> tuple[list[TipoMenu], int]:
    """Obtiene una página de tipos de menú con filtros y ordenamiento.

    Args:
        nombre (str): Subcadena a buscar en el nombre.
        activo (bool | None): True/False para filtrar por estado, o None para todos.
        orden (str): 'nombre' o 'id'.
        direccion (str): 'asc' o 'desc'.
        pagina (int): Número de página (1-based).
        por_pagina (int): Cantidad de elementos por página.

    Returns:
        tuple[list[TipoMenu], int]: (lista_tipos_menu, total_registros).
    """
    stmt = select(TipoMenu)

    if nombre:
        stmt = stmt.where(TipoMenu.nombre.ilike(f"%{nombre.strip()}%"))

    if activo is not None:
        stmt = stmt.where(TipoMenu.activo.is_(activo))

    # Conteo total con los mismos filtros
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.session.scalar(count_stmt) or 0

    # Ordenamiento
    campo_orden = TipoMenu.id if orden == "id" else TipoMenu.nombre
    if direccion == "desc":
        stmt = stmt.order_by(campo_orden.desc(), TipoMenu.id.desc())
    else:
        stmt = stmt.order_by(campo_orden.asc(), TipoMenu.id.asc())

    # Paginación
    offset = max(0, (pagina - 1) * por_pagina)
    stmt = stmt.offset(offset).limit(por_pagina)

    items = list(db.session.scalars(stmt))
    return items, total


def contar_personal_asociado(tipo_menu_id: int) -> int:
    """Cuenta la cantidad de registros de personal asignados a este tipo de menú."""
    stmt = select(func.count(Personal.id)).where(
        Personal.tipo_menu_id == tipo_menu_id
    )
    return db.session.scalar(stmt) or 0


def contar_solicitudes_asociadas(tipo_menu_id: int) -> int:
    """Cuenta la cantidad de solicitudes asociadas a este tipo de menú."""
    stmt = select(func.count(Solicitud.id)).where(
        Solicitud.tipo_menu_id == tipo_menu_id
    )
    return db.session.scalar(stmt) or 0


def tiene_asociaciones(tipo_menu_id: int) -> bool:
    """Indica si el tipo de menú tiene referencias en personal o solicitudes."""
    return (
        contar_personal_asociado(tipo_menu_id) > 0
        or contar_solicitudes_asociadas(tipo_menu_id) > 0
    )

