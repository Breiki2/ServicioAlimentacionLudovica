"""Validaciones de entrada para cupos."""


def _id_valido(valor):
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
