"""Validaciones del lado del servidor para tipos de menú."""

from typing import Mapping

NOMBRE_MAX = 50
ESTADOS_VALIDOS = {"activo": True, "inactivo": False}
ORDENES_LISTADO = ("nombre", "id")
DIRECCIONES_LISTADO = ("asc", "desc")


def _entero_positivo(valor: str | int | None) -> int | None:
    """Convierte valor a entero mayor a cero si es válido."""
    try:
        numero = int(str(valor).strip())
    except (TypeError, ValueError):
        return None
    return numero if numero > 0 else None


def validar_tipo_menu(
    nombre: str | None, activo: str | bool | None = "activo"
) -> tuple[dict, dict]:
    """Valida los datos de entrada para la creación o edición de un tipo de menú.

    Args:
        nombre (str | None): Nombre del tipo de menú.
        activo (str | bool | None): Estado activo o inactivo.

    Returns:
        tuple[dict, dict]: (datos_normalizados, errores). Si no hay errores,
        el diccionario de errores está vacío.
    """
    errores: dict[str, str] = {}
    nombre_limpio = (nombre or "").strip()

    if not nombre_limpio:
        errores["nombre"] = "El nombre es obligatorio."
    elif len(nombre_limpio) > NOMBRE_MAX:
        errores["nombre"] = (
            f"El nombre no puede superar los {NOMBRE_MAX} caracteres."
        )

    # Normalizar estado booleano o string
    if isinstance(activo, bool):
        activo_bool = activo
    else:
        activo_txt = (activo or "activo").strip().lower()
        if activo_txt not in ESTADOS_VALIDOS:
            errores["activo"] = "El estado debe ser Activo o Inactivo."
            activo_bool = True
        else:
            activo_bool = ESTADOS_VALIDOS[activo_txt]

    datos = {
        "nombre": nombre_limpio,
        "activo": activo_bool,
    }
    return datos, errores


def validar_filtros_listado(args: Mapping[str, str]) -> tuple[dict, dict]:
    """Valida y normaliza los filtros de búsqueda, orden y paginación.

    Args:
        args (Mapping[str, str]): Diccionario de parámetros recibidos.

    Returns:
        tuple[dict, dict]: (filtros, errores). Los valores no válidos se
        reemplazan por valores predeterminados y se reportan en errores.
    """
    errores: dict[str, str] = {}

    nombre = (args.get("nombre") or "").strip()
    if len(nombre) > NOMBRE_MAX:
        errores["nombre"] = (
            f"El nombre no puede superar los {NOMBRE_MAX} caracteres."
        )
        nombre = ""

    activo_raw = (args.get("activo") or "").strip().lower()
    activo = None
    if activo_raw in ESTADOS_VALIDOS:
        activo = ESTADOS_VALIDOS[activo_raw]
    elif activo_raw and activo_raw != "todos":
        errores["activo"] = "El estado debe ser Activo, Inactivo o Todos."

    orden = (args.get("orden") or "nombre").strip().lower()
    if orden not in ORDENES_LISTADO:
        errores["orden"] = "El criterio de orden no es válido."
        orden = "nombre"

    direccion = (args.get("dir") or "asc").strip().lower()
    if direccion not in DIRECCIONES_LISTADO:
        errores["dir"] = "El sentido del orden no es válido."
        direccion = "asc"

    pagina_raw = (args.get("page") or "").strip()
    pagina = _entero_positivo(pagina_raw) if pagina_raw else 1
    if pagina is None:
        errores["page"] = "La página solicitada no es válida."
        pagina = 1

    filtros = {
        "nombre": nombre,
        "activo": activo,
        "orden": orden,
        "direccion": direccion,
        "pagina": pagina,
    }
    return filtros, errores

