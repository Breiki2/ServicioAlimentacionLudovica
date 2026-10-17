"""Servicios del dominio de usuarios: altas, ediciones, bloqueo y bajas."""

from sqlalchemy import delete, func, insert
from sqlalchemy.exc import IntegrityError

from core.configuracion.services import obtener_elementos_por_pagina
from core.database import db
from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROLES_VALIDOS,
)
from core.models.jefe_sector import jefes_sector
from core.models.sector import Sector
from core.models.user import User
from core.users.exceptions import EmailAlreadyExistsError
from core.users.queries import (
    find_rol_by_nombre,
    find_sector_id_by_user_id,
    find_user_by_dni,
    find_user_by_email,
    find_user_by_email_excluding,
    find_user_by_id,
    listar_usuarios,
    tiene_pedidos_confirmados,
)
from core.auth.services import hash_password
from core.sectores.services import obtener_sector_utilizable
from core.users.validators import validar_alta_usuario, validar_modificacion_usuario


def modificar_user(user_id: int, datos: dict) -> tuple[User | None, dict]:
    """Modifica los datos de un usuario y su asociación de sector si aplica.

    La contraseña vacía conserva el hash existente. Los cambios del usuario y
    de la asociación Jefe–sector se guardan en una única transacción.
    """
    usuario = find_user_by_id(user_id)
    if usuario is None or usuario.fecha_eliminacion is not None:
        return None, {"general": "El usuario no existe."}

    datos_normalizados, errores = validar_modificacion_usuario(
        dni=datos.get("dni"),
        email=datos.get("email"),
        nombre=datos.get("nombre"),
        apellido=datos.get("apellido"),
        activo=datos.get("activo"),
        rol=datos.get("rol"),
        sector_id=datos.get("sector_id"),
        password=datos.get("password", ""),
    )
    if errores:
        return None, errores

    rol = find_rol_by_nombre(datos_normalizados["rol"])
    if rol is None:
        return None, {"rol": "El rol seleccionado no existe."}
    if rol.nombre not in ROLES_VALIDOS:
        return None, {"rol": "El rol seleccionado no está habilitado para usuarios."}

    # Un administrador no puede ser bloqueado ni desactivado (CRI-12)
    if (usuario.rol.nombre == ROL_ADMINISTRADOR or rol.nombre == ROL_ADMINISTRADOR) and datos_normalizados["activo"] is False:
        return None, {"activo": "Los administradores no pueden ser bloqueados ni desactivados."}

    if find_user_by_email_excluding(datos_normalizados["email"], user_id):
        return None, {"email": "Ya existe un usuario con ese correo electrónico."}
    if find_user_by_dni(datos_normalizados["dni"], user_id):
        return None, {"dni": "Ya existe un usuario con ese DNI."}

    sector_id = None
    if rol.nombre == ROL_JEFE_SERVICIO:
        sector_id = datos_normalizados["sector_id"]
        if sector_id is None and usuario.rol.nombre == ROL_JEFE_SERVICIO:
            sector_id = find_sector_id_by_user_id(usuario.id)
        if sector_id is None:
            return None, {"sector_id": "El Jefe de Servicio debe estar asociado a un sector activo."}
        _, error_sector = obtener_sector_utilizable(sector_id)
        if error_sector:
            return None, {"sector_id": error_sector}

    usuario.dni = datos_normalizados["dni"]
    usuario.email = datos_normalizados["email"]
    usuario.nombre = datos_normalizados["nombre"]
    usuario.apellido = datos_normalizados["apellido"]
    usuario.activo = datos_normalizados["activo"]
    usuario.rol_id = rol.id
    usuario.fecha_modificacion = func.now()
    if datos_normalizados["password"]:
        usuario.password_hash = hash_password(datos_normalizados["password"])

    try:
        db.session.execute(delete(jefes_sector).where(jefes_sector.c.usuario_id == usuario.id))
        if sector_id is not None:
            db.session.execute(
                insert(jefes_sector).values(usuario_id=usuario.id, sector_id=sector_id)
            )
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if find_user_by_email_excluding(datos_normalizados["email"], user_id):
            return None, {"email": "el correo electrónico ya está en uso por otro usuario."}
        if find_user_by_dni(datos_normalizados["dni"], user_id):
            return None, {"dni": "el DNI ya está en uso por otro usuario."}
        return None, {"general": "No se pudo guardar el cambio porque los datos cambiaron simultáneamente."}

    return usuario, {}

def crear_usuario(datos: dict) -> tuple[User | None, dict]:
    """Crea un nuevo usuario validando campos, unicidad de correo y DNI, y rol.

    Si el rol es Jefe de Servicio, registra la asociación en `jefes_sector`.
    Returns:
        tuple: (usuario_creado, {}) en caso de éxito o (None, errores) ante fallo.
    """
    datos_normalizados, errores = validar_alta_usuario(
        dni=datos.get("dni"),
        email=datos.get("email"),
        nombre=datos.get("nombre"),
        apellido=datos.get("apellido"),
        rol=datos.get("rol"),
        sector_id=datos.get("sector_id"),
        password=datos.get("password", ""),
        confirm_password=datos.get("confirm_password", ""),
    )
    if errores:
        return None, errores

    rol = find_rol_by_nombre(datos_normalizados["rol"])
    if rol is None:
        return None, {"rol": "El rol seleccionado no existe."}
    if rol.nombre not in ROLES_VALIDOS:
        return None, {"rol": "El rol seleccionado no está habilitado para usuarios."}

    if find_user_by_email(datos_normalizados["email"]):
        return None, {"email": "Ya existe un usuario con ese correo electrónico."}
    if find_user_by_dni(datos_normalizados["dni"], excluding_id=0):
        return None, {"dni": "Ya existe un usuario con ese DNI."}

    sector_id = None
    if rol.nombre == ROL_JEFE_SERVICIO:
        sector_id = datos_normalizados["sector_id"]
        if sector_id is None:
            return None, {"sector_id": "El Jefe de Servicio debe estar asociado a un sector activo."}
        _, error_sector = obtener_sector_utilizable(sector_id)
        if error_sector:
            return None, {"sector_id": error_sector}

    nuevo_usuario = User(
        dni=datos_normalizados["dni"],
        email=datos_normalizados["email"],
        password_hash=hash_password(datos_normalizados["password"]),
        nombre=datos_normalizados["nombre"],
        apellido=datos_normalizados["apellido"],
        activo=True,
        rol_id=rol.id,
    )
    db.session.add(nuevo_usuario)
    db.session.flush()

    if sector_id is not None:
        db.session.execute(
            insert(jefes_sector).values(usuario_id=nuevo_usuario.id, sector_id=sector_id)
        )

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if find_user_by_email(datos_normalizados["email"]):
            return None, {"email": "Ya existe un usuario con ese correo electrónico."}
        if find_user_by_dni(datos_normalizados["dni"], excluding_id=0):
            return None, {"dni": "Ya existe un usuario con ese DNI."}
        return None, {"general": "Error al guardar el usuario en la base de datos."}

    return nuevo_usuario, {}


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
    # Si es Jefe de Servicio con pedidos confirmados, no puede ser eliminado.
    if user.rol.nombre == ROL_JEFE_SERVICIO and tiene_pedidos_confirmados(user_id):
        raise ValueError(
            f"El jefe de servicio {user.email} tiene pedidos confirmados y no puede ser eliminado."
        )

    user.delete()
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, {"general": "Error al guardar los cambios en la base de datos."}
    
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
    por_pagina = obtener_elementos_por_pagina()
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
