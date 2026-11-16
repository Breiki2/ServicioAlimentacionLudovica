"""Servicios de negocio para la configuracion general del sistema."""

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from core.configuracion import queries
from core.configuracion.queries import CONFIGURACION_ID
from core.configuracion.validators import validar_configuracion
from core.constants import (
    MAINTENANCE_MESSAGE_DEFAULT,
    MAINTENANCE_MODE_DEFAULT,
    PAGE_SIZE_DEFAULT,
)
from core.database import db
from core.models.configuracion import (
    DEFAULT_HORA_CORTE,
    DEFAULT_HORARIOS_COMIDA,
    Configuracion,
)

MSG_CONFLICTO = "No se pudo guardar la configuracion. Intenta de nuevo."


def _configuracion_por_defecto() -> Configuracion:
    """Construye una configuracion transitoria con los valores por defecto."""
    return Configuracion(
        id=CONFIGURACION_ID,
        elementos_por_pagina=PAGE_SIZE_DEFAULT,
        modo_mantenimiento=MAINTENANCE_MODE_DEFAULT,
        mensaje_mantenimiento=MAINTENANCE_MESSAGE_DEFAULT,
        hora_corte_pedidos=DEFAULT_HORA_CORTE,
        **{
            f"hora_{prefijo}_{comida}": valor
            for comida, (inicio, fin) in DEFAULT_HORARIOS_COMIDA.items()
            for prefijo, valor in (("inicio", inicio), ("fin", fin))
        },
    )


def obtener_configuracion() -> Configuracion:
    """Obtiene la configuracion general o una copia con valores por defecto.

    Returns:
        Configuracion: Fila persistida de configuracion general, o una instancia
        no persistida si todavia no fue creada por seed o por el Administrador.
    """
    return queries.get_configuracion() or _configuracion_por_defecto()


def obtener_elementos_por_pagina() -> int:
    """Devuelve el valor de paginacion que deben usar los listados.

    Returns:
        int: Cantidad de elementos por pagina configurada.
    """
    configuracion = queries.get_configuracion()
    if configuracion is None:
        return PAGE_SIZE_DEFAULT
    return configuracion.elementos_por_pagina


def serializar_configuracion(configuracion: Configuracion | None = None) -> dict:
    """Convierte la configuracion general en un diccionario serializable."""
    configuracion = configuracion or obtener_configuracion()
    horarios = {
        comida: {
            "inicio": (getattr(configuracion, f"hora_inicio_{comida}") or inicio).strftime("%H:%M"),
            "fin": (getattr(configuracion, f"hora_fin_{comida}") or fin).strftime("%H:%M"),
        }
        for comida, (inicio, fin) in DEFAULT_HORARIOS_COMIDA.items()
    }
    return {
        "elementos_por_pagina": configuracion.elementos_por_pagina,
        "hora_corte_pedidos": (configuracion.hora_corte_pedidos or DEFAULT_HORA_CORTE).strftime("%H:%M"),
        "horarios_comida": horarios,
        "modo_mantenimiento": configuracion.modo_mantenimiento,
        "mensaje_mantenimiento": configuracion.mensaje_mantenimiento,
    }


def actualizar_configuracion(
    elementos_por_pagina,
    modo_mantenimiento=False,
    mensaje_mantenimiento="",
    hora_corte_pedidos=DEFAULT_HORA_CORTE,
    horarios_comida=None,
) -> tuple[Configuracion | None, dict]:
    """Actualiza los parametros generales configurables.

    Args:
        elementos_por_pagina: Cantidad de registros por pagina a guardar.
        modo_mantenimiento: Indicador del modo mantenimiento.
        mensaje_mantenimiento: Texto visible durante el mantenimiento.

    Returns:
        tuple[Configuracion | None, dict]: Configuracion actualizada y errores.
    """
    datos, errores = validar_configuracion(
        elementos_por_pagina,
        modo_mantenimiento,
        mensaje_mantenimiento,
        hora_corte_pedidos,
        horarios_comida,
    )
    if errores:
        return None, errores

    configuracion = queries.get_configuracion()
    if configuracion is None:
        configuracion = Configuracion(id=CONFIGURACION_ID)
        db.session.add(configuracion)

    configuracion.elementos_por_pagina = datos["elementos_por_pagina"]
    configuracion.modo_mantenimiento = datos["modo_mantenimiento"]
    configuracion.mensaje_mantenimiento = datos["mensaje_mantenimiento"]
    configuracion.hora_corte_pedidos = datos["hora_corte_pedidos"]
    for comida, (inicio, fin) in datos["horarios_comida"].items():
        setattr(configuracion, f"hora_inicio_{comida}", inicio)
        setattr(configuracion, f"hora_fin_{comida}", fin)
    configuracion.fecha_modificacion = func.now()

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, {"general": MSG_CONFLICTO}

    return configuracion, {}


def estado_mantenimiento() -> tuple[bool, str]:
    """Indica si el sistema está en modo mantenimiento y con qué mensaje.

    Returns:
        tuple[bool, str]: (modo activo, mensaje configurado). Si la
        configuración todavía no existe, el modo se considera inactivo.
    """
    configuracion = queries.get_configuracion()
    if configuracion is None:
        return MAINTENANCE_MODE_DEFAULT, MAINTENANCE_MESSAGE_DEFAULT
    return configuracion.modo_mantenimiento, configuracion.mensaje_mantenimiento
