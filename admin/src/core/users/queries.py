from core.database import db
from core.models.estado import Estado
from core.models.jefe_sector import jefes_sector
from core.models.pedido import Pedido
from core.models.rol import Rol
from core.models.sector import Sector
from core.models.user import User
from sqlalchemy import String, asc, cast, desc, func, select


def find_user_by_id(user_id: int) -> User | None:
    """Busca un usuario por su ID en la DB. Devuelve None si no se encuentra."""
    return db.session.get(User, user_id)


def find_user_by_email(email: str) -> User | None:
    """Busca un usuario por su email en la DB. Devuelve None si no se encuentra."""
    stmt = select(User).where(
        User.email == email.strip().lower(),
        User.fecha_eliminacion.is_(None)
    )
    return db.session.scalar(stmt)


def find_user_by_email_excluding(email: str, user_id: int) -> User | None:
    """Busca otro usuario vigente con el correo indicado."""
    stmt = select(User).where(
        func.lower(User.email) == email.strip().lower(),
        User.id != user_id,
        User.fecha_eliminacion.is_(None),
    )
    return db.session.scalar(stmt)


def find_user_by_dni(dni: int, excluding_id: int) -> User | None:
    """Busca otro usuario vigente con el DNI indicado."""
    stmt = select(User).where(
        User.dni == dni,
        User.id != excluding_id,
        User.fecha_eliminacion.is_(None),
    )
    return db.session.scalar(stmt)


def find_rol_by_nombre(nombre: str) -> Rol | None:
    """Busca un rol por su nombre exacto."""
    stmt = select(Rol).where(Rol.nombre == nombre)
    return db.session.scalar(stmt)


def find_sector_id_by_user_id(user_id: int) -> int | None:
    """Obtiene el sector asociado a un usuario Jefe de Servicio."""
    stmt = select(jefes_sector.c.sector_id).where(jefes_sector.c.usuario_id == user_id)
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


def listar_usuarios(
    email: str | None = None,
    nombre: str | None = None,
    dni: str | None = None,
    activo: bool | None = None,
    rol_id: int | None = None,
    sector_id: int | None = None,
    orden: str = "fecha_creacion",
    direccion: str = "asc",
    pagina: int = 1,
    por_pagina: int = 25,
) -> tuple[list[User], int]:
    """Lista usuarios con filtros combinables, ordenamiento y paginación.

    Realiza un outerjoin a la tabla jefes_sector y sectores para poder
    filtrar por sector y exponer el sector del Jefe en la respuesta,
    sin excluir usuarios de otros roles.

    Args:
        email (str | None): Filtro parcial sobre el correo electrónico.
        nombre (str | None): Filtro parcial sobre nombre o apellido.
        dni (str | None): Filtro parcial sobre el DNI (se trata como texto).
        activo (bool | None): True = solo activos, False = solo inactivos.
        rol_id (int | None): ID del rol a filtrar.
        sector_id (int | None): ID del sector; filtra solo Jefes de ese sector.
        orden (str): Campo de ordenamiento. Valores válidos:
            "fecha_creacion", "apellido_nombre", "email".
        direccion (str): "asc" o "desc".
        pagina (int): Número de página (base 1).
        por_pagina (int): Registros por página.

    Returns:
        tuple: (lista de usuarios en la página, total de registros que cumplen los filtros).
    """
    # Base: solo usuarios no eliminados
    base = (
        select(User)
        .join(Rol, Rol.id == User.rol_id)
        .outerjoin(jefes_sector, jefes_sector.c.usuario_id == User.id)
        .outerjoin(Sector, Sector.id == jefes_sector.c.sector_id)
        .where(User.fecha_eliminacion.is_(None))
    )

    # --- Filtros opcionales ---
    if email:
        base = base.where(User.email.ilike(f"%{email.strip()}%"))
    if nombre:
        termino = f"%{nombre.strip()}%"
        base = base.where(
            User.nombre.ilike(termino) | User.apellido.ilike(termino)
        )
    if dni:
        base = base.where(cast(User.dni, String).ilike(f"%{dni.strip()}%"))
    if activo is not None:
        base = base.where(User.activo == activo)
    if rol_id is not None:
        base = base.where(User.rol_id == rol_id)
    if sector_id is not None:
        base = base.where(jefes_sector.c.sector_id == sector_id)

    # --- Ordenamiento ---
    _columnas_orden = {
        "fecha_creacion": User.fecha_creacion,
        "apellido_nombre": (User.apellido, User.nombre),
        "email": User.email,
    }
    col = _columnas_orden.get(orden, User.fecha_creacion)
    aplicar = asc if direccion == "asc" else desc

    if isinstance(col, tuple):
        base = base.order_by(aplicar(col[0]), aplicar(col[1]))
    else:
        base = base.order_by(aplicar(col))

    # --- Total (antes de paginar) ---
    stmt_count = select(func.count()).select_from(base.subquery())
    total = db.session.scalar(stmt_count)

    # --- Paginación ---
    offset = (pagina - 1) * por_pagina
    stmt_page = base.offset(offset).limit(por_pagina)
    usuarios = list(db.session.scalars(stmt_page))

    return usuarios, total


def listar_roles() -> list[Rol]:
    """Retorna todos los roles ordenados por id."""
    stmt = select(Rol).order_by(Rol.id)
    return list(db.session.scalars(stmt))


def listar_sectores_activos() -> list[Sector]:
    """Retorna los sectores activos y no eliminados, ordenados por nombre."""
    stmt = (
        select(Sector)
        .where(Sector.activo.is_(True), Sector.fecha_eliminacion.is_(None))
        .order_by(Sector.nombre)
    )
    return list(db.session.scalars(stmt))
