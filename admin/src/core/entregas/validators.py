"""Validación del cuerpo de la API de entregas."""

from core.authorizations.validators import ID_MAX

CAMPOS_ENTREGA = {"tipo_comida_id", "responsable_id", "personas"}
CAMPOS_SERVIDOR = {"fecha", "hora", "usuario_id"}


def _es_id(valor):
    """Indica si el valor es un entero positivo dentro del rango de la base."""
    return (
        isinstance(valor, int)
        and not isinstance(valor, bool)
        and 0 < valor <= ID_MAX
    )


def validar_entrega(datos):
    """Valida comida, responsable y personas con el menú que retiran.

    Fecha, hora y usuario los completa el servidor: si el cliente los envía
    se rechazan.

    Args:
        datos (object): Cuerpo JSON recibido.

    Returns:
        tuple[dict, dict]: Datos normalizados y errores por campo.
    """
    if not isinstance(datos, dict):
        return {}, {"general": "El cuerpo debe ser un objeto JSON."}

    errores = {}
    for campo in datos:
        if campo in CAMPOS_SERVIDOR:
            errores[campo] = "Lo completa el servidor; no debe enviarse."
        elif campo not in CAMPOS_ENTREGA:
            errores[campo] = "El campo no está permitido."

    for campo in ("tipo_comida_id", "responsable_id"):
        if not _es_id(datos.get(campo)):
            errores[campo] = "Debe ser un identificador entero positivo."

    personas = datos.get("personas")
    if not isinstance(personas, list) or not personas:
        errores["personas"] = "Debe enviarse una lista no vacía de personas."
        personas = []

    vistos = set()
    for indice, persona in enumerate(personas):
        clave = f"personas[{indice}]"
        if not isinstance(persona, dict):
            errores[clave] = "Debe ser un objeto JSON."
            continue
        if set(persona) - {"personal_id", "tipo_menu_id"}:
            errores[clave] = "Solo se admiten personal_id y tipo_menu_id."
        personal_id = persona.get("personal_id")
        if not _es_id(personal_id):
            errores[f"{clave}.personal_id"] = (
                "Debe ser un identificador entero positivo."
            )
        elif personal_id in vistos:
            errores[f"{clave}.personal_id"] = "La persona está repetida."
        else:
            vistos.add(personal_id)
        if not _es_id(persona.get("tipo_menu_id")):
            errores[f"{clave}.tipo_menu_id"] = (
                "Debe ser un identificador entero positivo."
            )

    if errores:
        return {}, errores
    return {
        "tipo_comida_id": datos["tipo_comida_id"],
        "responsable_id": datos["responsable_id"],
        "personas": [
            {
                "personal_id": persona["personal_id"],
                "tipo_menu_id": persona["tipo_menu_id"],
            }
            for persona in personas
        ],
    }, {}
