NOMBRE_MAX = 50
DESCRIPCION_MAX = 255
ESTADOS_VALIDOS = {"activo": True, "inactivo": False}


def validar_sector(nombre, descripcion, estado):
    """Valida los datos de entrada de un sector.

    Args:
        nombre (str | None): Nombre del sector.
        descripcion (str | None): Descripción del sector.
        estado (str | None): "activo" o "inactivo".

    Returns:
        tuple[dict, dict]: (datos, errores). `datos` contiene los valores
        normalizados (strings sin espacios extremos y estado como bool);
        `errores` mapea cada campo con su mensaje. Si `errores` está vacío,
        los datos son válidos.
    """
    errores = {}
    nombre = (nombre or "").strip()
    descripcion = (descripcion or "").strip()
    estado = (estado or "").strip().lower()

    if not nombre:
        errores["nombre"] = "El nombre es obligatorio."
    elif len(nombre) > NOMBRE_MAX:
        errores["nombre"] = f"El nombre no puede superar los {NOMBRE_MAX} caracteres."

    if not descripcion:
        errores["descripcion"] = "La descripción es obligatoria."
    elif len(descripcion) > DESCRIPCION_MAX:
        errores["descripcion"] = f"La descripción no puede superar los {DESCRIPCION_MAX} caracteres."

    if estado not in ESTADOS_VALIDOS:
        errores["estado"] = "El estado debe ser Activo o Inactivo."

    datos = {
        "nombre": nombre,
        "descripcion": descripcion,
        "estado": ESTADOS_VALIDOS.get(estado),
    }
    return datos, errores


def validar_ids_jefes(ids):
    """Valida el formato de los ids de usuarios elegidos como responsables.

    Args:
        ids (list[str]): Ids tal como llegan del formulario.

    Returns:
        tuple[list[int], dict]: (ids sin repetidos convertidos a int, errores).
    """
    try:
        return sorted({int(i) for i in ids}), {}
    except (TypeError, ValueError):
        return [], {"jefes": "La selección de responsables no es válida."}
