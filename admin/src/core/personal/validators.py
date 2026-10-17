"""Validaciones de entrada del dominio de personal."""

import re
from datetime import date

NOMBRE_MAX = 50
APELLIDO_MAX = 50
# 7 u 8 dígitos sin ceros a la izquierda (se guarda como entero y el 0 se perdería).
DNI_PATRON = re.compile(r"[1-9][0-9]{6,7}")
ID_PATRON = re.compile(r"[0-9]+")
# Máximo de una columna INTEGER de PostgreSQL: un id mayor haría fallar la consulta.
ID_MAX = 2_147_483_647
ESTADOS_VALIDOS = {"activo": True, "inactivo": False}


def _como_texto(valor):
    """Normaliza un valor recibido en el JSON (string o entero) a texto sin espacios extremos.

    Args:
        valor (object): Valor tal como llega en la solicitud.

    Returns:
        str: El texto normalizado, o "" si el valor es None o de otro tipo.
    """
    if isinstance(valor, str):
        return valor.strip()
    if isinstance(valor, int) and not isinstance(valor, bool):
        return str(valor)
    return ""


def _validar_id(valor):
    """Convierte a int un id recibido en el JSON.

    Args:
        valor (str | int | None): Id tal como llega en la solicitud.

    Returns:
        int | None: El id convertido, o None si está vacío o no es un entero positivo.
    """
    valor = _como_texto(valor)
    if not ID_PATRON.fullmatch(valor) or not 0 < int(valor) <= ID_MAX:
        return None
    return int(valor)


def validar_id_recurso(valor):
    """Verifica que un ID de ruta quepa en el INTEGER de PostgreSQL."""
    return _validar_id(valor) is not None


def validar_personal(
    dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id
):
    """Valida el formato de los datos de entrada de una persona del hospital.

    Solo controla formato y obligatoriedad; la existencia de los tipos y del
    sector, la unicidad del DNI y la regla Fijo/Residente se verifican en
    `services.py`, porque requieren consultar la base de datos.
    """
    errores = {}
    dni = _como_texto(dni)
    nombre = _como_texto(nombre)
    apellido = _como_texto(apellido)

    if not dni:
        errores["dni"] = "El DNI es obligatorio."
    elif not DNI_PATRON.fullmatch(dni):
        errores["dni"] = (
            "El DNI debe tener 7 u 8 dígitos, sin puntos, espacios ni ceros iniciales."
        )

    if not nombre:
        errores["nombre"] = "El nombre es obligatorio."
    elif len(nombre) > NOMBRE_MAX:
        errores["nombre"] = (
            f"El nombre no puede superar los {NOMBRE_MAX} caracteres."
        )

    if not apellido:
        errores["apellido"] = "El apellido es obligatorio."
    elif len(apellido) > APELLIDO_MAX:
        errores["apellido"] = (
            f"El apellido no puede superar los {APELLIDO_MAX} caracteres."
        )

    if isinstance(estado, bool):
        estado_valor = estado
    else:
        estado_valor = ESTADOS_VALIDOS.get(_como_texto(estado).lower())
        if estado_valor is None:
            errores["estado"] = "El estado debe ser Activo o Inactivo."

    tipo_personal = _validar_id(tipo_personal_id)
    if tipo_personal is None:
        errores["tipo_personal_id"] = "Seleccioná un tipo de personal."

    tipo_menu = _validar_id(tipo_menu_id)
    if tipo_menu is None:
        errores["tipo_menu_id"] = "Seleccioná un tipo de menú."

    sector = None
    sin_sector = sector_id is None or (
        isinstance(sector_id, str) and not sector_id.strip()
    )
    if not sin_sector:
        sector = _validar_id(sector_id)
        if sector is None:
            errores["sector_id"] = "El sector seleccionado no es válido."

    datos = {
        "dni": int(dni) if "dni" not in errores else None,
        "nombre": nombre,
        "apellido": apellido,
        "estado": estado_valor,
        "tipo_personal_id": tipo_personal,
        "tipo_menu_id": tipo_menu,
        "sector_id": sector,
    }
    return datos, errores


def validar_filtros_personal(args):
    """Normaliza filtros de API y rechaza valores inválidos con errores por campo."""
    errores = {}
    filtros = {
        "dni": args.get("dni", "").strip(),
        "nombre": args.get("nombre", "").strip(),
    }
    if filtros["dni"] and (
        not filtros["dni"].isascii()
        or not filtros["dni"].isdigit()
        or len(filtros["dni"]) > 8
    ):
        errores["dni"] = "El filtro de DNI debe contener hasta 8 dígitos."
    if len(filtros["nombre"]) > 101:
        errores["nombre"] = "El filtro de nombre es demasiado largo."
    for campo in ("sector_id", "tipo_personal_id"):
        valor = args.get(campo)
        filtros[campo] = _validar_id(valor) if valor else None
        if valor and filtros[campo] is None:
            errores[campo] = (
                "El filtro debe ser un identificador positivo válido."
            )
    estados = {
        "activo": True,
        "true": True,
        "1": True,
        "inactivo": False,
        "false": False,
        "0": False,
        "todos": None,
        "all": None,
    }
    estado = args.get("estado", args.get("activo", "activo")).strip().lower()
    if estado not in estados:
        errores["estado"] = "El estado debe ser activo, inactivo o todos."
    filtros["activo"] = estados.get(estado, True)
    filtros["orden"] = args.get("orden", "apellido_nombre")
    if filtros["orden"] not in ("apellido_nombre", "dni", "fecha_creacion"):
        errores["orden"] = "El criterio de orden no es válido."
    filtros["direccion"] = args.get(
        "direccion", args.get("dir", "asc")
    ).lower()
    if filtros["direccion"] not in ("asc", "desc"):
        errores["direccion"] = "La dirección debe ser asc o desc."
    filtros["pagina"] = _validar_id(args.get("page", "1"))
    if filtros["pagina"] is None:
        errores["page"] = "La página debe ser un entero positivo."
    if args.get("fecha"):
        try:
            date.fromisoformat(args["fecha"])
        except ValueError:
            errores["fecha"] = "La fecha debe tener formato ISO (AAAA-MM-DD)."
    return filtros, errores
