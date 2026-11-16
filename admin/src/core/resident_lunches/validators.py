"""Validación de la entrada de almuerzos para residentes."""

from datetime import date

from core.pedidos.validators import _validar_fecha_iso, _validar_id_persona


def validar_generacion(datos, hoy=None):
    """Normaliza el rango y las exclusiones sin consultar la base de datos."""
    if not isinstance(datos, dict):
        return {}, {"general": "El cuerpo debe ser un objeto JSON."}

    errores = {}
    for campo in datos.keys() - {"fecha_inicio", "fecha_fin", "excluidos"}:
        errores[campo] = "El campo no está permitido."
    inicio = _validar_fecha_iso(datos.get("fecha_inicio"))
    fin = _validar_fecha_iso(datos.get("fecha_fin"))
    if inicio is None:
        errores["fecha_inicio"] = "Ingresá una fecha válida en formato AAAA-MM-DD."
    if fin is None:
        errores["fecha_fin"] = "Ingresá una fecha válida en formato AAAA-MM-DD."
    if inicio and fin:
        if inicio > fin:
            errores["fecha_fin"] = "La fecha final no puede ser anterior a la inicial."
        elif inicio < (hoy or date.today()):
            errores["fecha_inicio"] = "El período no puede incluir fechas pasadas."

    excluidos = datos.get("excluidos", [])
    if not isinstance(excluidos, list):
        errores["excluidos"] = "Las exclusiones deben ser una lista de identificadores."
        excluidos = []
    else:
        ids = [_validar_id_persona(valor) for valor in excluidos]
        if any(valor is None for valor in ids) or len(set(ids)) != len(ids):
            errores["excluidos"] = "Las exclusiones deben ser identificadores válidos y sin repetir."
        else:
            excluidos = ids

    return {"fecha_inicio": inicio, "fecha_fin": fin, "excluidos": excluidos}, errores
