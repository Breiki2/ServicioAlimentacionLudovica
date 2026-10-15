"""Servicios de consulta de comidas autorizadas y su entrega."""

from core.comidas_autorizadas.queries import consultar_comidas_autorizadas
from core.configuracion.services import obtener_elementos_por_pagina
from core.personal.queries import find_personal_by_id


def listar_comidas_autorizadas(filtros):
    """Devuelve la página de comidas autorizadas y los totales del filtro.

    Args:
        filtros (dict): Filtros validados, incluida la `pagina`.

    Returns:
        tuple[dict, int]: Respuesta serializable y código HTTP.
    """
    filtros = dict(filtros)
    pagina = filtros.pop("pagina")
    por_pagina = obtener_elementos_por_pagina()
    filas, totales = consultar_comidas_autorizadas(
        filtros, pagina, por_pagina
    )
    return {
        "comidas": [_serializar_comida(fila) for fila in filas],
        "totales": _serializar_totales(totales),
        "paginacion": {
            "total": totales.autorizadas,
            "pagina": pagina,
            "por_pagina": por_pagina,
            "total_paginas": max(
                1, (totales.autorizadas + por_pagina - 1) // por_pagina
            ),
        },
    }, 200


def obtener_comidas_autorizadas_persona(personal_id, fecha):
    """Devuelve las comidas autorizadas de una persona en una fecha.

    Una persona inactiva conserva sus comidas autorizadas; solo una ficha
    inexistente o eliminada responde 404.

    Args:
        personal_id (int): Id de la persona.
        fecha (date): Fecha de los pedidos a consultar.

    Returns:
        tuple[dict, int]: Respuesta serializable y código HTTP.
    """
    persona = find_personal_by_id(personal_id)
    if persona is None or persona.is_deleted:
        return {"error": "La persona no existe."}, 404
    filas, totales = consultar_comidas_autorizadas(
        {"personal_id": personal_id, "fecha": fecha}
    )
    return {
        "persona": _serializar_persona(persona),
        "fecha": fecha.isoformat(),
        "comidas": [_serializar_comida(fila) for fila in filas],
        "totales": _serializar_totales(totales),
    }, 200


def _serializar_persona(persona):
    """Datos de identificación que muestra el kiosco del comedor."""
    return {
        "id": persona.id,
        "dni": persona.dni,
        "nombre": persona.nombre,
        "apellido": persona.apellido,
    }


def _serializar_comida(fila):
    """Convierte una solicitud autorizada con su entrega en JSON."""
    solicitud, pedido, persona, sector, comida, menu, fecha_entrega = fila
    return {
        "solicitud_id": solicitud.id,
        "pedido_id": pedido.id,
        "fecha": pedido.fecha_pedido.date().isoformat(),
        "sector": {"id": sector.id, "nombre": sector.nombre},
        "tipo_comida": {"id": comida.id, "nombre": comida.nombre},
        "tipo_menu": {"id": menu.id, "nombre": menu.nombre},
        "persona": _serializar_persona(persona),
        "entregada": solicitud.entrega_id is not None,
        "fecha_entrega": (
            fecha_entrega.isoformat() if fecha_entrega is not None else None
        ),
    }


def _serializar_totales(totales):
    """Indica cuánto de lo autorizado ya fue entregado."""
    return {
        "autorizadas": totales.autorizadas,
        "entregadas": totales.entregadas,
        "pendientes": totales.autorizadas - totales.entregadas,
    }
