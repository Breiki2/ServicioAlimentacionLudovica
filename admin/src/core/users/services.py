from sqlalchemy.exc import IntegrityError

from core.database import db
from core.constants import ROL_JEFE_SERVICIO, ROL_ADMINISTRADOR
from core.models.user import User
from core.users.exceptions import EmailAlreadyExistsError
from core.users.queries import find_user_by_id, tiene_pedidos_pendientes, find_user_by_email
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

    user.estado = not user.estado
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