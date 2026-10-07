from core.database import db
from core.users.queries import find_user_by_id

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