"""Consultas de lectura del dominio de personal."""

from sqlalchemy import String, and_, asc, cast, desc, func, or_, select

from core.constants import TIPO_PERSONAL_RESIDENTE, PAGE_SIZE_DEFAULT
from core.database import db
from core.models.entrega import Entrega
from core.models.personal import Personal
from core.models.sector import Sector
from core.models.solicitud import Solicitud
from core.models.tipo_menu import TipoMenu
from core.models.tipo_personal import TipoPersonal


def find_personal_by_id(personal_id: int) -> Personal | None:
    """Busca un personal por su ID en la DB. Devuelve None si no se encuentra."""
    return db.session.get(Personal, personal_id)


def tiene_historial_personal(personal_id: int) -> bool:
    """Indica si la persona tiene solicitudes o retiros, incluidos históricos.

    Las autorizaciones se vinculan a las solicitudes. Se consideran también
    los pedidos eliminados lógicamente para conservar toda la trazabilidad.
    """
    solicitudes = select(Solicitud.id).where(
        Solicitud.personal_id == personal_id
    )
    retiros = select(Entrega.id).where(Entrega.personal_id == personal_id)
    return db.session.scalar(select(solicitudes.exists() | retiros.exists()))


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


def get_personal_by_dni_excluyendo_id(dni: int, personal_id: int) -> Personal | None:
    """Busca otra persona no eliminada por DNI, excluyendo el ID especificado.

    Args:
        dni (int): DNI a buscar.
        personal_id (int): ID de la persona a excluir de la búsqueda.

    Returns:
        Personal | None: La persona encontrada o None si no existe.
    """
    stmt = select(Personal).where(
        Personal.dni == dni,
        Personal.id != personal_id,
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


def listar_personal(
    dni: str | None = None,
    nombre: str | None = None,
    sector_id: int | None = None,
    tipo_personal_id: int | None = None,
    activo: bool | None = True,
    es_jefe_servicio: bool = False,
    sector_id_jefe: int | None = None,
    orden: str = "apellido_nombre",
    direccion: str = "asc",
    pagina: int = 1,
    por_pagina: int = PAGE_SIZE_DEFAULT,
) -> tuple[list[Personal], int]:
    """Lista fichas de personal con filtros combinados, ordenamiento y paginación.

    Args:
        dni (str | None): Filtro parcial sobre DNI.
        nombre (str | None): Filtro parcial sobre nombre o apellido.
        sector_id (int | None): ID del sector a filtrar.
        tipo_personal_id (int | None): ID del tipo de personal.
        activo (bool | None): True = solo activos (default), False = solo inactivos, None = todos.
        es_jefe_servicio (bool): Indica si el usuario autenticado es Jefe de Servicio.
        sector_id_jefe (int | None): ID del sector asignado al Jefe de Servicio (None si no tiene sector asignado).
        orden (str): Campo de ordenamiento ("apellido_nombre", "dni", "fecha_creacion").
        direccion (str): Direccion ("asc" o "desc").
        pagina (int): Número de página (base 1).
        por_pagina (int): Cantidad máxima por página (máx 25).

    Returns:
        tuple: (lista de Personal, total de registros coincidentes).
    """
    base = (
        select(Personal)
        .join(TipoPersonal, TipoPersonal.id == Personal.tipo_personal_id)
        .join(TipoMenu, TipoMenu.id == Personal.tipo_menu_id)
        .outerjoin(Sector, Sector.id == Personal.sector_id)
        .where(Personal.fecha_eliminacion.is_(None))
    )

    # --- Regla de negocio para Jefe de Servicio ---
    if es_jefe_servicio:
        if sector_id_jefe is not None:
            base = base.where(
                (Personal.sector_id == sector_id_jefe)
                | (TipoPersonal.nombre == TIPO_PERSONAL_RESIDENTE)
            )
        else:
            # Si es Jefe de Servicio sin sector asignado aún, solo puede ver a las personas de tipo Residente.
            base = base.where(TipoPersonal.nombre == TIPO_PERSONAL_RESIDENTE)
    elif sector_id is not None:
        base = base.where(Personal.sector_id == sector_id)


    # --- Filtros adicionales ---
    if dni:
        base = base.where(cast(Personal.dni, String).ilike(f"%{dni.strip()}%"))

    if nombre:
        palabras = [
            parte for parte in nombre.replace(",", " ").split() if parte
        ]
        if len(palabras) > 1:
            base = base.where(
                and_(
                    *(
                        or_(
                            Personal.nombre.ilike(f"%{palabra}%"),
                            Personal.apellido.ilike(f"%{palabra}%"),
                        )
                        for palabra in palabras
                    )
                )
            )
        else:
            termino = f"%{(palabras[0] if palabras else nombre.strip())}%"
            base = base.where(
                Personal.nombre.ilike(termino) | Personal.apellido.ilike(termino)
            )

    if tipo_personal_id is not None:
        base = base.where(Personal.tipo_personal_id == tipo_personal_id)

    if activo is not None:
        base = base.where(Personal.estado == activo)

    # --- Ordenamiento ---
    _columnas_orden = {
        "apellido_nombre": (Personal.apellido, Personal.nombre),
        "dni": Personal.dni,
        "fecha_creacion": Personal.fecha_creacion,
    }
    col = _columnas_orden.get(orden, (Personal.apellido, Personal.nombre))
    aplicar = asc if direccion == "asc" else desc

    if isinstance(col, tuple):
        base = base.order_by(aplicar(col[0]), aplicar(col[1]))
    else:
        base = base.order_by(aplicar(col))

    # --- Conteo total ---
    stmt_count = select(func.count()).select_from(base.subquery())
    total = db.session.scalar(stmt_count)

    # --- Paginación ---
    offset = (pagina - 1) * por_pagina
    stmt_page = base.offset(offset).limit(por_pagina)
    personas = list(db.session.scalars(stmt_page))

    return personas, total

