"""Servicios de negocio para la gestión de tipos de menú."""

import logging
from sqlalchemy.exc import IntegrityError

from core.configuracion.services import obtener_elementos_por_pagina
from core.database import db
from core.models.tipo_menu import TipoMenu
from core.tipos_menu import queries
from core.tipos_menu.validators import validar_tipo_menu

logger = logging.getLogger(__name__)

RETIRO_ELIMINAR = "eliminar"
RETIRO_DESACTIVAR = "desactivar"

MSG_NOMBRE_DUPLICADO = "Ya existe un tipo de menú con ese nombre."
MSG_NOMBRE_DUPLICADO_INACTIVO = (
    "Ya existe un tipo de menú con ese nombre y se encuentra inactivo. "
    "Podés reactivarlo desde su edición."
)
MSG_YA_INACTIVO = (
    "El tipo de menú ya está inactivo y tiene información asociada, "
    "por lo que no puede eliminarse."
)


def crear_tipo_menu(
    nombre: str, activo: str | bool = "activo"
) -> tuple[TipoMenu | None, dict]:
    """Crea un tipo de menú validando nombre, estado y unicidad.

    Args:
        nombre (str): Nombre del tipo de menú.
        activo (str | bool): Estado ('activo', 'inactivo' o booleano).

    Returns:
        tuple[TipoMenu | None, dict]: (tipo_menu, errores). Si hubo errores,
        `tipo_menu` es None y `errores` contiene los mensajes correspondientes.
    """
    datos, errores = validar_tipo_menu(nombre, activo)
    if "nombre" not in errores:
        existente = queries.get_tipo_menu_by_nombre(datos["nombre"])
        if existente:
            if not existente.activo:
                errores["nombre"] = MSG_NOMBRE_DUPLICADO_INACTIVO
            else:
                errores["nombre"] = MSG_NOMBRE_DUPLICADO

    if errores:
        return None, errores

    tipo_menu = TipoMenu(nombre=datos["nombre"], activo=datos["activo"])
    db.session.add(tipo_menu)
    try:
        db.session.commit()
        logger.info(
            "Tipo de menú '%s' (ID %s) creado exitosamente.",
            tipo_menu.nombre,
            tipo_menu.id,
        )
    except IntegrityError:
        db.session.rollback()
        logger.warning(
            "Conflicto de integridad al crear tipo de menú '%s'.",
            datos["nombre"],
        )
        return None, {"nombre": MSG_NOMBRE_DUPLICADO}

    return tipo_menu, {}


def modificar_tipo_menu(
    tipo_menu: TipoMenu, nombre: str, activo: str | bool
) -> tuple[TipoMenu | None, dict]:
    """Modifica el nombre y estado de un tipo de menú existente.

    Args:
        tipo_menu (TipoMenu): Instancia a modificar.
        nombre (str): Nuevo nombre.
        activo (str | bool): Nuevo estado.

    Returns:
        tuple[TipoMenu | None, dict]: (tipo_menu, errores).
    """
    datos, errores = validar_tipo_menu(nombre, activo)
    if "nombre" not in errores:
        existente = queries.get_tipo_menu_by_nombre(
            datos["nombre"], excluir_id=tipo_menu.id
        )
        if existente:
            if not existente.activo:
                errores["nombre"] = MSG_NOMBRE_DUPLICADO_INACTIVO
            else:
                errores["nombre"] = MSG_NOMBRE_DUPLICADO

    if errores:
        return None, errores

    tipo_menu.nombre = datos["nombre"]
    tipo_menu.activo = datos["activo"]
    try:
        db.session.commit()
        logger.info(
            "Tipo de menú ID %s actualizado: nombre='%s', activo=%s.",
            tipo_menu.id,
            tipo_menu.nombre,
            tipo_menu.activo,
        )
    except IntegrityError:
        db.session.rollback()
        logger.warning(
            "Conflicto de integridad al actualizar tipo de menú ID %s a '%s'.",
            tipo_menu.id,
            datos["nombre"],
        )
        return None, {"nombre": MSG_NOMBRE_DUPLICADO}

    return tipo_menu, {}


def evaluar_retiro(
    tipo_menu: TipoMenu,
) -> tuple[str | None, str | None, dict]:
    """Evalúa la acción posible al retirar un tipo de menú.

    - Si no tiene personal ni solicitudes: se puede eliminar físicamente.
    - Si tiene información asociada y está activo: se desactiva.
    - Si tiene información asociada y ya está inactivo: no se puede eliminar.

    Args:
        tipo_menu (TipoMenu): Instancia a evaluar.

    Returns:
        tuple[str | None, str | None, dict]: (accion, error, detalles).
        `accion` es RETIRO_ELIMINAR o RETIRO_DESACTIVAR.
    """
    personal_count = queries.contar_personal_asociado(tipo_menu.id)
    solicitudes_count = queries.contar_solicitudes_asociadas(tipo_menu.id)
    detalles = {
        "personal": personal_count,
        "solicitudes": solicitudes_count,
        "total_asociaciones": personal_count + solicitudes_count,
    }

    if detalles["total_asociaciones"] == 0:
        return RETIRO_ELIMINAR, None, detalles

    if not tipo_menu.activo:
        return None, MSG_YA_INACTIVO, detalles

    return RETIRO_DESACTIVAR, None, detalles


def retirar_tipo_menu(tipo_menu: TipoMenu) -> tuple[str | None, str | None]:
    """Ejecuta el retiro de un tipo de menú (eliminación física o desactivación).

    Args:
        tipo_menu (TipoMenu): Instancia a retirar.

    Returns:
        tuple[str | None, str | None]: (accion_realizada, error).
    """
    accion, error, _ = evaluar_retiro(tipo_menu)
    if error:
        return None, error

    if accion == RETIRO_ELIMINAR:
        db.session.delete(tipo_menu)
    else:
        tipo_menu.activo = False

    db.session.commit()
    logger.info(
        "Tipo de menú ID %s retirado con acción '%s'.",
        tipo_menu.id,
        accion,
    )
    return accion, None


def obtener_listado_tipos_menu(filtros: dict) -> dict:
    """Obtiene una página de tipos de menú con metadatos de paginación.

    Args:
        filtros (dict): Filtros normalizados por validar_filtros_listado.

    Returns:
        dict: tipos_menu, total, pagina, total_paginas, por_pagina.
    """
    por_pagina = obtener_elementos_por_pagina()
    pagina = filtros["pagina"]
    criterios = {
        "nombre": filtros["nombre"],
        "activo": filtros["activo"],
        "orden": filtros["orden"],
        "direccion": filtros["direccion"],
        "por_pagina": por_pagina,
    }

    tipos_menu, total = queries.listar_tipos_menu(pagina=pagina, **criterios)
    total_paginas = max(1, -(-total // por_pagina))
    if pagina > total_paginas:
        pagina = total_paginas
        tipos_menu, total = queries.listar_tipos_menu(pagina=pagina, **criterios)

    return {
        "tipos_menu": tipos_menu,
        "total": total,
        "pagina": pagina,
        "total_paginas": total_paginas,
        "por_pagina": por_pagina,
    }


def obtener_tipo_menu(tipo_menu_id: int) -> TipoMenu | None:
    """Obtiene un tipo de menú por identificador."""
    return queries.get_tipo_menu_by_id(tipo_menu_id)

