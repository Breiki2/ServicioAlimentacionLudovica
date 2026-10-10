"""Validaciones del dominio de configuracion general."""

PAGINACION_MIN = 1
PAGINACION_MAX = 25
MENSAJE_MANTENIMIENTO_MAX = 255


def _normalizar_modo_mantenimiento(valor) -> bool:
    """Convierte el valor recibido para modo mantenimiento a booleano."""
    if isinstance(valor, bool):
        return valor
    if valor is None:
        return False
    if isinstance(valor, str):
        return valor.strip().lower() in {"1", "true", "on", "si", "activo"}
    return bool(valor)


def validar_configuracion(
    elementos_por_pagina,
    modo_mantenimiento=False,
    mensaje_mantenimiento="",
) -> tuple[dict, dict]:
    """Valida los parametros generales editables por el Administrador.

    Args:
        elementos_por_pagina: Cantidad de registros por pagina recibida desde
            el formulario o desde otro cliente.
        modo_mantenimiento: Indicador del modo mantenimiento.
        mensaje_mantenimiento: Texto visible mientras el sistema esta en
            mantenimiento.

    Returns:
        tuple[dict, dict]: Datos normalizados y errores por campo.
    """
    errores = {}

    try:
        elementos_normalizados = int(elementos_por_pagina)
    except (TypeError, ValueError):
        elementos_normalizados = None
        errores["elementos_por_pagina"] = "La cantidad debe ser un numero entero."

    if elementos_normalizados is not None:
        if not PAGINACION_MIN <= elementos_normalizados <= PAGINACION_MAX:
            errores["elementos_por_pagina"] = (
                f"La cantidad debe estar entre {PAGINACION_MIN} y {PAGINACION_MAX}."
            )

    modo_normalizado = _normalizar_modo_mantenimiento(modo_mantenimiento)
    mensaje_normalizado = (mensaje_mantenimiento or "").strip()

    if len(mensaje_normalizado) > MENSAJE_MANTENIMIENTO_MAX:
        errores["mensaje_mantenimiento"] = (
            f"El mensaje no puede superar los {MENSAJE_MANTENIMIENTO_MAX} caracteres."
        )

    if modo_normalizado and not mensaje_normalizado:
        errores["mensaje_mantenimiento"] = (
            "El mensaje es obligatorio cuando el modo mantenimiento esta activo."
        )

    return {
        "elementos_por_pagina": elementos_normalizados,
        "modo_mantenimiento": modo_normalizado,
        "mensaje_mantenimiento": mensaje_normalizado,
    }, errores
