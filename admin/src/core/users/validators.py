"""Validaciones de datos para las operaciones del dominio de usuarios."""

import re
from core.constants import ROLES_VALIDOS


_ID_RE = re.compile(r"[0-9]+")
_EMAIL_RE = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")


def _texto(valor):
    """Convierte valores de texto admitidos a texto sin espacios extremos."""
    return valor.strip() if isinstance(valor, str) else ""


def _id_positivo(valor):
    """Convierte un identificador entero positivo, o devuelve None."""
    if isinstance(valor, str):
        texto = _texto(valor)
    elif isinstance(valor, int) and not isinstance(valor, bool):
        texto = str(valor)
    else:
        texto = ""
    if not _ID_RE.fullmatch(texto):
        return None
    numero = int(texto)
    return numero if 0 < numero <= 2_147_483_647 else None


def validar_modificacion_usuario(dni, email, nombre, apellido, activo, rol, sector_id, password=""):
    """Normaliza y valida los campos recibidos para modificar un usuario.

    Los datos de perfil y el rol son obligatorios. La contraseña es opcional;
    el sector también puede omitirse para conservar la asociación actual de un
    Jefe de Servicio.
    """
    errores = {}

    if isinstance(dni, str):
        dni_texto = _texto(dni)
    elif isinstance(dni, int) and not isinstance(dni, bool):
        dni_texto = str(dni)
    else:
        dni_texto = ""
    if not dni_texto:
        errores["dni"] = "El DNI es obligatorio."
    elif not _ID_RE.fullmatch(dni_texto) or int(dni_texto) > 2_147_483_647:
        errores["dni"] = "El DNI debe contener solamente números."

    email_normalizado = _texto(email).lower()
    if not email_normalizado:
        errores["email"] = "El correo electrónico es obligatorio."
    elif len(email_normalizado) > 255 or not _EMAIL_RE.fullmatch(email_normalizado):
        errores["email"] = "Ingresá un correo electrónico válido."

    nombre_normalizado = _texto(nombre)
    if not nombre_normalizado:
        errores["nombre"] = "El nombre es obligatorio."
    elif len(nombre_normalizado) > 50:
        errores["nombre"] = "El nombre no puede superar los 50 caracteres."

    apellido_normalizado = _texto(apellido)
    if not apellido_normalizado:
        errores["apellido"] = "El apellido es obligatorio."
    elif len(apellido_normalizado) > 50:
        errores["apellido"] = "El apellido no puede superar los 50 caracteres."

    if isinstance(activo, bool):
        activo_normalizado = activo
    elif isinstance(activo, str) and activo.strip().lower() in ("true", "1", "activo"):
        activo_normalizado = True
    elif isinstance(activo, str) and activo.strip().lower() in ("false", "0", "inactivo"):
        activo_normalizado = False
    else:
        activo_normalizado = None
        errores["activo"] = "El estado debe ser Activo o Inactivo."

    if not isinstance(rol, str) or rol not in ROLES_VALIDOS:
        errores["rol"] = "Seleccioná un rol válido."

    sector_vacio = sector_id is None or (isinstance(sector_id, str) and not sector_id.strip())
    sector_normalizado = None if sector_vacio else _id_positivo(sector_id)
    if not sector_vacio and sector_normalizado is None:
        errores["sector_id"] = "El sector seleccionado no es válido."

    if password is None:
        password = ""
    if not isinstance(password, str):
        errores["password"] = "La contraseña debe ser texto."
        password = ""
    elif password and len(password) < 6:
        errores["password"] = "La contraseña debe tener al menos 6 caracteres."

    return {
        "dni": int(dni_texto) if "dni" not in errores else None,
        "email": email_normalizado,
        "nombre": nombre_normalizado,
        "apellido": apellido_normalizado,
        "activo": activo_normalizado,
        "rol": rol,
        "sector_id": sector_normalizado,
        "password": password,
    }, errores


def validar_alta_usuario(
    dni, email, nombre, apellido, rol, sector_id=None, password="", confirm_password=""
):
    """Normaliza y valida los campos requeridos para dar de alta un nuevo usuario.

    Todos los campos de perfil, rol y contraseña son obligatorios.
    Si el rol es Jefe de Servicio, el sector_id es obligatorio.
    """
    errores = {}

    if isinstance(dni, str):
        dni_texto = _texto(dni)
    elif isinstance(dni, int) and not isinstance(dni, bool):
        dni_texto = str(dni)
    else:
        dni_texto = ""
    if not dni_texto:
        errores["dni"] = "El DNI es obligatorio."
    elif not _ID_RE.fullmatch(dni_texto) or int(dni_texto) > 2_147_483_647:
        errores["dni"] = "El DNI debe contener solamente números."

    email_normalizado = _texto(email).lower()
    if not email_normalizado:
        errores["email"] = "El correo electrónico es obligatorio."
    elif len(email_normalizado) > 255 or not _EMAIL_RE.fullmatch(email_normalizado):
        errores["email"] = "Ingresá un correo electrónico válido."

    nombre_normalizado = _texto(nombre)
    if not nombre_normalizado:
        errores["nombre"] = "El nombre es obligatorio."
    elif len(nombre_normalizado) > 50:
        errores["nombre"] = "El nombre no puede superar los 50 caracteres."

    apellido_normalizado = _texto(apellido)
    if not apellido_normalizado:
        errores["apellido"] = "El apellido es obligatorio."
    elif len(apellido_normalizado) > 50:
        errores["apellido"] = "El apellido no puede superar los 50 caracteres."

    if not isinstance(rol, str) or rol not in ROLES_VALIDOS:
        errores["rol"] = "Seleccioná un rol válido."

    sector_vacio = sector_id is None or (isinstance(sector_id, str) and not sector_id.strip())
    sector_normalizado = None if sector_vacio else _id_positivo(sector_id)
    if not sector_vacio and sector_normalizado is None:
        errores["sector_id"] = "El sector seleccionado no es válido."
    elif rol == "Jefe de Servicio" and sector_normalizado is None:
        errores["sector_id"] = "El Jefe de Servicio debe estar asociado a un sector activo."

    if not isinstance(password, str) or not password:
        errores["password"] = "La contraseña es obligatoria."
    elif len(password) < 6:
        errores["password"] = "La contraseña debe tener al menos 6 caracteres."

    if not isinstance(confirm_password, str) or not confirm_password:
        errores["confirm_password"] = "Debes confirmar la contraseña."
    elif password and confirm_password != password:
        errores["confirm_password"] = "Las contraseñas no coinciden."

    return {
        "dni": int(dni_texto) if "dni" not in errores else None,
        "email": email_normalizado,
        "nombre": nombre_normalizado,
        "apellido": apellido_normalizado,
        "rol": rol,
        "sector_id": sector_normalizado,
        "password": password,
    }, errores
