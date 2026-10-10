from sqlalchemy.exc import IntegrityError

from core.database import db
from core.constants import ROL_JEFE_SERVICIO, ROL_ADMINISTRADOR, TIPO_PERSONAL_RESIDENTE
from core.models.personal import Personal
from core.personal import queries
from core.personal.queries import find_personal_by_id
from core.personal.validators import validar_personal
from core.sectores.services import obtener_sector_utilizable

MSG_DNI_DUPLICADO = "Ya existe una persona registrada con ese DNI."
MSG_TIPO_PERSONAL_INEXISTENTE = "El tipo de personal seleccionado no existe."
MSG_TIPO_MENU_INEXISTENTE = "El tipo de menú seleccionado no existe."
MSG_SECTOR_OBLIGATORIO = "El Personal Fijo debe estar asociado a un sector."
MSG_CONFLICTO = "No se pudo registrar a la persona por un cambio simultáneo en los datos. Intentá de nuevo."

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
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, {"general": "Error al guardar los cambios en la base de datos."}

    return True, f"El personal {personal.email} ha sido eliminado exitosamente."


def crear_personal(dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id):
    """Registra una persona del hospital para que pueda incorporarse a pedidos nominados.
    Retorna una tupla (personal, errores) """
    datos, errores = validar_personal(
        dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id
    )

    tipo_personal = None
    if "tipo_personal_id" not in errores:
        tipo_personal = queries.get_tipo_personal_by_id(datos["tipo_personal_id"])
        if tipo_personal is None:
            errores["tipo_personal_id"] = MSG_TIPO_PERSONAL_INEXISTENTE

    if "tipo_menu_id" not in errores and queries.get_tipo_menu_by_id(datos["tipo_menu_id"]) is None:
        errores["tipo_menu_id"] = MSG_TIPO_MENU_INEXISTENTE

    if "dni" not in errores and queries.get_personal_by_dni(datos["dni"]):
        errores["dni"] = MSG_DNI_DUPLICADO

    if tipo_personal is not None:
        if tipo_personal.nombre == TIPO_PERSONAL_RESIDENTE:
            datos["sector_id"] = None
            errores.pop("sector_id", None)
        elif "sector_id" not in errores:
            if datos["sector_id"] is None:
                errores["sector_id"] = MSG_SECTOR_OBLIGATORIO
            else:
                _, error_sector = obtener_sector_utilizable(datos["sector_id"])
                if error_sector:
                    errores["sector_id"] = error_sector

    if errores:
        return None, errores

    personal = Personal(**datos)
    db.session.add(personal)
    try:
        db.session.commit()
    except IntegrityError:
        # Otro request registró el mismo DNI entre la verificación y el commit.
        db.session.rollback()
        if queries.get_personal_by_dni(datos["dni"]):
            return None, {"dni": MSG_DNI_DUPLICADO}
        return None, {"general": MSG_CONFLICTO}

    return personal, {}