"""Validaciones del dominio de configuracion general."""

from datetime import datetime, time

from core.models.configuracion import DEFAULT_HORA_CORTE, DEFAULT_HORARIOS_COMIDA

PAGINACION_MIN = 1
PAGINACION_MAX = 25
MENSAJE_MANTENIMIENTO_MAX = 255
ORDEN_COMIDAS = ("desayuno", "almuerzo", "merienda", "cena")


def _minutos(hora: time) -> int:
    """Convierte una hora del día a minutos desde las 00:00."""
    return hora.hour * 60 + hora.minute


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
    errores_horarios = False
    for comida in ORDEN_COMIDAS:
        valores = horarios.get(comida, DEFAULT_HORARIOS_COMIDA[comida])
        if not isinstance(valores, (tuple, list)) or len(valores) != 2:
            errores[f"horario_{comida}"] = "Debe indicar inicio y fin."
            errores_horarios = True
            continue
        inicio = _normalizar_hora(valores[0])
        fin = _normalizar_hora(valores[1])
        if inicio is None:
            errores[f"hora_inicio_{comida}"] = "La hora debe tener formato HH:MM."
            errores_horarios = True
        if fin is None:
            errores[f"hora_fin_{comida}"] = "La hora debe tener formato HH:MM."
            errores_horarios = True
        if inicio is not None and fin is not None:
            if comida == "cena":
                if inicio == fin:
                    errores["horario_cena"] = (
                        "El inicio y el fin de la cena no pueden ser iguales."
                    )
                    errores_horarios = True
            elif inicio >= fin:
                errores[f"horario_{comida}"] = "El inicio debe ser anterior al fin."
                errores_horarios = True
            horas_normalizadas[comida] = (inicio, fin)

    if not errores_horarios and len(horas_normalizadas) == len(ORDEN_COMIDAS):
        enlaces = (
            ("desayuno", "almuerzo", "horario_almuerzo",
             "El almuerzo debe iniciar a la hora en que finaliza el desayuno."),
            ("almuerzo", "merienda", "horario_merienda",
             "La merienda debe iniciar a la hora en que finaliza el almuerzo."),
            ("merienda", "cena", "horario_cena",
             "La cena debe iniciar a la hora en que finaliza la merienda."),
            ("cena", "desayuno", "horario_cena",
             "El fin de la cena debe coincidir con el inicio del desayuno para "
             "cubrir las 24 horas sin huecos."),
        )
        errores_continuidad = False
        for actual, siguiente, clave_error, mensaje in enlaces:
            if horas_normalizadas[actual][1] != horas_normalizadas[siguiente][0]:
                errores.setdefault(clave_error, mensaje)
                errores_continuidad = True
        if not errores_continuidad:
            total_minutos = sum(
                (_minutos(fin) - _minutos(inicio)) % 1440
                for inicio, fin in horas_normalizadas.values()
            )
            if total_minutos != 1440:
                errores["horario_cena"] = (
                    "Los horarios de las cuatro comidas deben cubrir exactamente "
                    "las 24 horas sin solapamientos."
                )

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
