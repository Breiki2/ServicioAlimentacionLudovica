from sqlalchemy.exc import IntegrityError

from core.database import db
from core.constants import ROL_JEFE_SERVICIO, ROL_ADMINISTRADOR, PAGE_SIZE_DEFAULT
from core.models.jefe_sector import jefes_sector
from core.models.sector import Sector
from core.models.user import User
from core.users.exceptions import EmailAlreadyExistsError
from core.users.queries import (find_user_by_id, find_user_by_email, tiene_pedidos_pendientes, listar_usuarios)
from core.auth.services import hash_password

def crear_user(dni:int, email:str, password:str, nombre:str, apellido:str, rol_id:int) -> User:
    """Crea un nuevo usuario en la DB.
    Returns:
        User: La instancia del usuario creado.
    Raises:
        EmailAlreadyExistsError: Si el email ya existe en la DB.
    """

    user = find_user_by_email(email)
    if user:
        raise EmailAlreadyExistsError(f"El usuario con email {email} ya existe.")

    password_hash = hash_password(password)

    nuevo_usuario = User(
        dni=dni,
        email=email,
        password_hash=password_hash,
        nombre=nombre,
        apellido=apellido,
        rol_id=rol_id
    )
    db.session.add(nuevo_usuario)
    db.session.commit()
    return nuevo_usuario


def toggle_block_user(user_id: int) -> tuple[User | None, dict]:
    """Bloquea o desbloquea un usuario según su estado actual.

    No permite bloquear usuarios con rol Administrador.

    Args:
        user_id (int): ID del usuario a bloquear o desbloquear.

    Returns:
        tuple: (usuario modificado, {}) en caso de éxito,
            o (None, {"general": mensaje}) ante cualquier error.
    """
    user = find_user_by_id(user_id)
    if not user:
        return None, {"general": "El usuario no existe."}

    if user.rol.nombre == ROL_ADMINISTRADOR:
        return None, {"general": f"El usuario {user.email} tiene rol Administrador y no puede ser bloqueado."}

    user.activo = not user.activo
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, {"general": "Error al guardar los cambios en la base de datos."}

    return user, {}

def soft_delete_user(user_id:int) -> tuple[bool,str]:
    """Elimina lógicamente un usuario. Retorna una tupla (exito, mensaje) """
    user = find_user_by_id(user_id)
    if not user:
        raise ValueError(f"El usuario no existe.")
    # Los usuarios con rol Administrador no pueden ser eliminados
    if user.rol.nombre == ROL_ADMINISTRADOR:
        raise ValueError(f"El usuario {user.email} tiene rol Administrador y no puede ser eliminado.")
    # si tiene rol jefe de servicio y tiene pedidos pendientes, no puede ser eliminado
    if user.rol.nombre == ROL_JEFE_SERVICIO and tiene_pedidos_pendientes(user_id):
        raise ValueError(f"El jefe de servicio {user.email} tiene pedidos con estado pendiente y no puede ser eliminado.")

    user.delete()
    db.session.commit()
    return True, f"El usuario {user.email} ha sido eliminado exitosamente."


def obtener_listado_usuarios(filtros: dict, pagina: int = 1) -> dict:
    """Obtiene el listado de usuarios paginado y filtrado.

    Args:
        filtros (dict): Diccionario con parámetros opcionales de filtro y ordenamiento:
            - email (str | None)
            - nombre (str | None)
            - dni (str | None)
            - activo (bool | None)
            - rol_id (int | None)
            - sector_id (int | None)
            - orden (str): "fecha_creacion", "apellido_nombre", "email"
            - direccion (str): "asc", "desc"
        pagina (int): Número de página (1-indexed).

    Returns:
        dict: Diccionario con la lista serializada de usuarios y la metadata de paginación.
    """
    por_pagina = PAGE_SIZE_DEFAULT
    pagina = max(1, pagina)

    usuarios, total = listar_usuarios(
        email=filtros.get("email"),
        nombre=filtros.get("nombre"),
        dni=filtros.get("dni"),
        activo=filtros.get("activo"),
        rol_id=filtros.get("rol_id"),
        sector_id=filtros.get("sector_id"),
        orden=filtros.get("orden", "fecha_creacion"),
        direccion=filtros.get("direccion", "asc"),
        pagina=pagina,
        por_pagina=por_pagina,
    )

    total_paginas = (total + por_pagina - 1) // por_pagina if total > 0 else 1

    # Formatear lista de usuarios sin expone contraseña
    usuarios_data = []
    for u in usuarios:
        # Obtener el nombre del sector si es Jefe de Servicio (relación a través de jefes_sector)
        sector_nombre = None
        if u.rol.nombre == ROL_JEFE_SERVICIO:
            # Consultar sector asociado a través de la tabla intermedia / relación de sectores si existe
            stmt_sector = (
                db.session.query(Sector.nombre)
                .join(jefes_sector, jefes_sector.c.sector_id == Sector.id)
                .filter(jefes_sector.c.usuario_id == u.id)
                .first()
            )
            if stmt_sector:
                sector_nombre = stmt_sector[0]

        usuarios_data.append({
            "id": u.id,
            "dni": u.dni,
            "email": u.email,
            "nombre": u.nombre,
            "apellido": u.apellido,
            "activo": u.activo,
            "rol": u.rol.nombre,
            "sector": sector_nombre,
            "fecha_creacion": u.fecha_creacion.isoformat() if u.fecha_creacion else None,
        })

    return {
        "usuarios": usuarios_data,
        "paginacion": {
            "total": total,
            "pagina": pagina,
            "por_pagina": por_pagina,
            "total_paginas": total_paginas,
        }
    }
