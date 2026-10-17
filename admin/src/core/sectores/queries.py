"""Consultas de lectura del dominio de sectores."""

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from core.constants import ROL_JEFE_SERVICIO
from core.database import db
from core.models.jefe_sector import jefes_sector
from core.models.pedido import Pedido
from core.models.rol import Rol
from core.models.sector import Sector
from core.models.user import User


def get_sector_by_id(sector_id):
    """Busca un sector no eliminado por id.

    Args:
        sector_id (int): Id del sector.

    Returns:
        Sector | None: El sector encontrado o None si no existe.
    """
    stmt = select(Sector).where(
        Sector.id == sector_id,
        Sector.fecha_eliminacion.is_(None),
    )
    return db.session.scalars(stmt).first()


def get_sector_by_nombre(nombre, excluir_id=None):
    """Busca un sector no eliminado por nombre, sin distinguir mayúsculas.

    Args:
        nombre (str): Nombre a buscar.
        excluir_id (int | None): Id de un sector a ignorar (el que se edita).

    Returns:
        Sector | None: El sector encontrado o None si no existe.
    """
    stmt = select(Sector).where(
        func.lower(Sector.nombre) == nombre.lower(),
        Sector.fecha_eliminacion.is_(None),
    )
    if excluir_id is not None:
        stmt = stmt.where(Sector.id != excluir_id)
    return db.session.scalars(stmt).first()


def get_users_by_ids(ids):
    """Obtiene los usuarios no eliminados cuyos ids están en la lista.

    Args:
        ids (list[int]): Ids de usuarios.

    Returns:
        list[User]: Los usuarios encontrados (puede haber menos que ids).
    """
    if not ids:
        return []
    stmt = (
        select(User)
        .options(selectinload(User.rol))
        .where(User.id.in_(ids), User.fecha_eliminacion.is_(None))
    )
    return list(db.session.scalars(stmt))


def get_jefes_en_otro_sector(ids, sector_id):
    """Obtiene los usuarios de la lista que ya son responsables de otro sector.

    Args:
        ids (list[int]): Ids de usuarios a verificar.
        sector_id (int): Sector que se está editando (se ignora).

    Returns:
        list[tuple[User, Sector]]: Pares (usuario, sector al que pertenece).
    """
    if not ids:
        return []
    stmt = (
        select(User, Sector)
        .join(jefes_sector, jefes_sector.c.usuario_id == User.id)
        .join(Sector, Sector.id == jefes_sector.c.sector_id)
        .where(User.id.in_(ids), Sector.id != sector_id)
    )
    return list(db.session.execute(stmt).tuples())


def tiene_jefes_activos(sector_id):
    """Indica si el sector tiene asociado algún usuario activo y no eliminado.

    Args:
        sector_id (int): Id del sector.

    Returns:
        bool: True si hay al menos un usuario activo vinculado.
    """
    stmt = (
        select(jefes_sector.c.usuario_id)
        .join(User, User.id == jefes_sector.c.usuario_id)
        .where(
            jefes_sector.c.sector_id == sector_id,
            User.activo.is_(True),
            User.fecha_eliminacion.is_(None),
        )
    )
    return db.session.scalar(select(stmt.exists()))


def tiene_asociaciones(sector_id):
    """Indica si el sector tiene usuarios o pedidos asociados (activos o históricos).

    El personal todavía no tiene sector en el modelo (falta `personal_sector`);
    cuando exista, debe sumarse a esta verificación.

    Args:
        sector_id (int): Id del sector.

    Returns:
        bool: True si existe al menos una asociación.
    """
    usuarios = select(jefes_sector.c.usuario_id).where(jefes_sector.c.sector_id == sector_id)
    pedidos = select(Pedido.id).where(Pedido.sector_id == sector_id)
    return db.session.scalar(select(usuarios.exists() | pedidos.exists()))


def listar_jefes_servicio():
    """Lista los usuarios con rol Jefe de Servicio y el sector que tienen asignado.

    Returns:
        list[tuple[User, Sector | None]]: Pares (jefe, sector actual o None),
        ordenados por apellido y nombre.
    """
    stmt = (
        select(User, Sector)
        .join(User.rol)
        .outerjoin(jefes_sector, jefes_sector.c.usuario_id == User.id)
        .outerjoin(Sector, Sector.id == jefes_sector.c.sector_id)
        .where(Rol.nombre == ROL_JEFE_SERVICIO, User.fecha_eliminacion.is_(None))
        .order_by(User.apellido, User.nombre)
    )
    return list(db.session.execute(stmt).tuples())


def listar_sectores(nombre="", activo=None, jefe_id=None, orden="nombre",
                    direccion="asc", pagina=1, por_pagina=25):
    """Lista los sectores no eliminados con filtros combinables, orden y paginación.

    Incluye los sectores inactivos (salvo que se filtre por estado). El filtro
    por jefe usa EXISTS para que un sector con varios jefes no se repita.

    Args:
        nombre (str): Filtro parcial sobre el nombre, sin distinguir mayúsculas.
        activo (bool | None): True = activos, False = inactivos, None = todos.
        jefe_id (int | None): Id del Jefe de Servicio asociado.
        orden (str): "nombre" o "fecha_creacion".
        direccion (str): "asc" o "desc".
        pagina (int): Número de página (base 1).
        por_pagina (int): Registros por página.

    Returns:
        tuple[list[Sector], int]: (sectores de la página con sus jefes cargados,
        total de sectores que cumplen los filtros).
    """
    condiciones = [Sector.fecha_eliminacion.is_(None)]
    if nombre:
        condiciones.append(Sector.nombre.icontains(nombre, autoescape=True))
    if activo is not None:
        condiciones.append(Sector.activo.is_(activo))
    if jefe_id is not None:
        condiciones.append(
            select(jefes_sector.c.usuario_id)
            .where(
                jefes_sector.c.sector_id == Sector.id,
                jefes_sector.c.usuario_id == jefe_id,
            )
            .exists()
        )

    total = db.session.scalar(select(func.count(Sector.id)).where(*condiciones))

    columna = func.lower(Sector.nombre) if orden == "nombre" else Sector.fecha_creacion
    if direccion == "desc":
        orden_sql = (columna.desc(), Sector.id.desc())
    else:
        orden_sql = (columna.asc(), Sector.id.asc())

    stmt = (
        select(Sector)
        .options(selectinload(Sector.jefes))
        .where(*condiciones)
        .order_by(*orden_sql)
        .offset((pagina - 1) * por_pagina)
        .limit(por_pagina)
    )
    return list(db.session.scalars(stmt)), total
