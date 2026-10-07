from core.database import db
from core.constants import ROL_JEFE_SERVICIO, ROL_ADMINISTRADOR
from core.users.queries import find_user_by_id, tiene_pedidos_pendientes

def toggle_block_user(user_id:int) -> tuple[bool,str]:
    """Bloquea o desbloquea un usuario. Retorna una tupla (exito, mensaje) """
    user = find_user_by_id(user_id)
    if not user:
        raise ValueError(f"El usuario no existe.")
    # Regla de Negocio 3: Los usuarios con rol Administrador no pueden ser bloqueados
    if user.rol_id == 1 and user.estado:
        raise ValueError(f"El usuario {user.email} tiene rol Administrador y no puede ser bloqueado.")

    user.estado = not user.estado
    db.session.commit()
    if user.estado:
        return True, f"El usuario {user.email} ha sido desbloqueado exitosamente."
    else:
        return True, f"El usuario {user.email} ha sido bloqueado exitosamente."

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