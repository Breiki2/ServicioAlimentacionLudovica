"""Validadores de entradas de la API de autorizaciones."""


def validar_decisiones_autorizacion(datos):
    """Valida decisiones nominadas y devuelve IDs junto a su decisión."""
    errores = {}
    if not isinstance(datos, dict):
        return [], {"general": "El cuerpo debe ser un objeto JSON."}

    solicitudes = datos.get("solicitudes")
    if not isinstance(solicitudes, list) or not solicitudes:
        return [], {
            "solicitudes": "Debe enviarse una lista no vacía de solicitudes."
        }

    decisiones = []
    ids_vistos = set()
    for indice, elemento in enumerate(solicitudes):
        if not isinstance(elemento, dict):
            errores[f"solicitudes[{indice}]"] = "Debe ser un objeto JSON."
            continue

        solicitud_id = elemento.get("solicitud_id")
        autorizada = elemento.get("autorizada")
        if (
            isinstance(solicitud_id, bool)
            or not isinstance(solicitud_id, int)
            or solicitud_id < 1
        ):
            errores[f"solicitudes[{indice}].solicitud_id"] = (
                "Debe ser un entero positivo."
            )
        elif solicitud_id in ids_vistos:
            errores[f"solicitudes[{indice}].solicitud_id"] = (
                "La solicitud está repetida."
            )
        else:
            ids_vistos.add(solicitud_id)

        if not isinstance(autorizada, bool):
            errores[f"solicitudes[{indice}].autorizada"] = (
                "Debe ser un valor booleano."
            )

        if (
            isinstance(solicitud_id, int)
            and not isinstance(solicitud_id, bool)
            and solicitud_id > 0
            and isinstance(autorizada, bool)
        ):
            decisiones.append(
                {"solicitud_id": solicitud_id, "autorizada": autorizada}
            )

    if errores:
        return [], errores
    return decisiones, {}
