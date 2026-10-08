from core.database import db
from core.constants import ROL_JEFE_SERVICIO, ROL_ADMINISTRADOR
from core.personal.queries import find_personal_by_id

def soft_delete_personal(personal_id:int, current_user: dict) -> tuple[bool,str]:
    """Elimina lógicamente un personal. Retorna una tupla (exito, mensaje) """
    personal = find_personal_by_id(personal_id)
    if not personal:
        raise ValueError(f"El personal no existe.")
    if current_user.rol.nombre != ROL_ADMINISTRADOR and current_user.rol.nombre != ROL_JEFE_SERVICIO:
        raise ValueError(f"Solo un usuario con rol Administrador o el Jefe de servicio puede eliminar personal.")
    if current_user.rol.nombre == ROL_JEFE_SERVICIO and personal.sector_id != current_user.sector_id:
        raise ValueError(f"El Jefe de servicio solo puede eliminar personal de su propio sector.")

    personal.delete()
    db.session.commit()
    return True, f"El personal {personal.email} ha sido eliminado exitosamente."