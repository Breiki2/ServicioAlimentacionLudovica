"""Validaciones de entrada para cupos."""


def _id_valido(valor):
    """Indica si el valor es un entero positivo (los booleanos no cuentan como
    enteros).
    """
    return isinstance(valor, int) and not isinstance(valor, bool) and valor > 0


def validar_cupo(datos):
    """Valida los campos básicos recibidos para crear un cupo."""
    errores = {}
    if not isinstance(datos, dict):
        return {}, {"general": "El cuerpo debe ser un objeto JSON."}

    sector_id = datos.get("sector_id", datos.get("sector"))
    comida_id = datos.get("tipo_comida_id", datos.get("comida"))
    cantidad = datos.get("cantidad")

    if not _id_valido(sector_id):
        errores["sector"] = "El sector debe ser un identificador positivo."
    if not _id_valido(comida_id):
        errores["comida"] = "La comida debe ser un identificador positivo."
    if not _id_valido(cantidad):
        errores["cantidad"] = "La cantidad debe ser un entero mayor que cero."

    return {
        "sector_id": sector_id,
        "tipo_comida_id": comida_id,
        "cantidad": cantidad,
    }, errores


def _filtro_id(valor):
    """Convierte un filtro de la query string en un id positivo, o devuelve
    None si no es válido.
    """
    try:
        valor = int(str(valor).strip())
    except (TypeError, ValueError):
        return None
    return valor if valor > 0 else None


def validar_filtros_api(args):
    """Valida los filtros de listado de cupos."""
    errores = {}
    filtros = {}
    for campo, alias in (
        ("sector_id", "sector"),
        ("tipo_comida_id", "tipo_comida"),
    ):
        valor = args.get(campo, args.get(alias))
        filtros[campo] = _filtro_id(valor) if valor else None
        if valor and filtros[campo] is None:
            errores[campo] = "El filtro debe ser un identificador positivo válido."

    filtros["pagina"] = _filtro_id(args.get("page", "1"))
    if filtros["pagina"] is None:
        errores["page"] = "La página debe ser un entero positivo."
    return filtros, errores
