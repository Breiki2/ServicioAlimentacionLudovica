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


ORDENES_LISTADO = ("nombre", "fecha_creacion")
DIRECCIONES_LISTADO = ("asc", "desc")


def _entero_positivo(valor):
    """Convierte `valor` a un entero mayor a cero.

    Args:
        valor (str | None): Valor recibido.

    Returns:
        int | None: El entero, o None si no es un entero positivo.
    """
    try:
        numero = int(str(valor).strip())
    except (TypeError, ValueError):
        return None
    return numero if numero > 0 else None


def validar_filtros_listado(args):
    """Valida y normaliza los filtros, el orden y la página del listado de sectores.

    Los valores inválidos se reemplazan por el valor por defecto y se informan
    en `errores`, para que el listado se muestre igual.

    Args:
        args (Mapping[str, str]): Parámetros recibidos (nombre, estado,
            jefe_id, orden, dir, page).

    Returns:
        tuple[dict, dict]: (filtros, errores). `filtros` contiene nombre
        (str), estado (bool | None, None = todos), jefe_id (int | None),
        orden (str), direccion (str) y pagina (int).
    """
    errores = {}

    nombre = (args.get("nombre") or "").strip()
    if len(nombre) > NOMBRE_MAX:
        errores["nombre"] = f"El nombre no puede superar los {NOMBRE_MAX} caracteres."
        nombre = ""

    estado_txt = (args.get("estado") or "").strip().lower()
    estado = ESTADOS_VALIDOS.get(estado_txt)
    if estado_txt and estado is None:
        errores["estado"] = "El estado debe ser Activo o Inactivo."

    jefe_txt = (args.get("jefe_id") or "").strip()
    jefe_id = _entero_positivo(jefe_txt) if jefe_txt else None
    if jefe_txt and jefe_id is None:
        errores["jefe_id"] = "El Jefe de Servicio seleccionado no es válido."

    orden = (args.get("orden") or "nombre").strip().lower()
    if orden not in ORDENES_LISTADO:
        errores["orden"] = "El criterio de orden no es válido."
        orden = "nombre"

    direccion = (args.get("dir") or "asc").strip().lower()
    if direccion not in DIRECCIONES_LISTADO:
        errores["dir"] = "El sentido del orden no es válido."
        direccion = "asc"

    pagina_txt = (args.get("page") or "").strip()
    pagina = _entero_positivo(pagina_txt) if pagina_txt else 1
    if pagina is None:
        errores["page"] = "La página solicitada no es válida."
        pagina = 1

    filtros = {
        "nombre": nombre,
        "estado": estado,
        "jefe_id": jefe_id,
        "orden": orden,
        "direccion": direccion,
        "pagina": pagina,
    }
    return filtros, errores
