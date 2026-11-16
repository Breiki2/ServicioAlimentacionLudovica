"""Validaciones del dominio de configuracion general."""

from datetime import datetime, time

from core.models.configuracion import DEFAULT_HORA_CORTE, DEFAULT_HORARIOS_COMIDA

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
    hora_corte_pedidos=DEFAULT_HORA_CORTE,
    horarios_comida=None,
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

    horarios = horarios_comida or DEFAULT_HORARIOS_COMIDA
    horas_normalizadas = {}
    for comida in DEFAULT_HORARIOS_COMIDA:
        valores = horarios.get(comida, DEFAULT_HORARIOS_COMIDA[comida])
        if not isinstance(valores, (tuple, list)) or len(valores) != 2:
            errores[f"horario_{comida}"] = "Debe indicar inicio y fin."
            continue
        inicio = _normalizar_hora(valores[0])
        fin = _normalizar_hora(valores[1])
        if inicio is None:
            errores[f"hora_inicio_{comida}"] = "La hora debe tener formato HH:MM."
        if fin is None:
            errores[f"hora_fin_{comida}"] = "La hora debe tener formato HH:MM."
        if inicio is not None and fin is not None:
            if inicio >= fin:
                errores[f"horario_{comida}"] = "El inicio debe ser anterior al fin."
            horas_normalizadas[comida] = (inicio, fin)

    corte = _normalizar_hora(hora_corte_pedidos)
    if corte is None:
        errores["hora_corte_pedidos"] = "La hora debe tener formato HH:MM."

    return {
        "elementos_por_pagina": elementos_normalizados,
        "modo_mantenimiento": modo_normalizado,
        "mensaje_mantenimiento": mensaje_normalizado,
        "hora_corte_pedidos": corte,
        "horarios_comida": horas_normalizadas,
    }, errores


def _normalizar_hora(valor) -> time | None:
    """Convierte una hora HH:MM o un valor TIME a hora de Python."""
    if isinstance(valor, time):
        return valor.replace(second=0, microsecond=0)
    if not isinstance(valor, str):
        return None
    try:
        return datetime.strptime(valor.strip(), "%H:%M").time()
    except ValueError:
        return None
