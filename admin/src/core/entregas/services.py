"""Servicio de registro de entregas de comidas autorizadas."""

import logging
from datetime import date

from core.comidas_autorizadas.queries import bloquear_solicitudes_autorizadas
from core.database import db
from core.entregas.queries import consultar_resumen_entregas
from core.entregas.validators import validar_entrega
from core.models import Entrega
from core.personal.queries import find_personal_by_id

_LOGGER = logging.getLogger(__name__)


def registrar_entrega(datos, usuario):
    """Registra el retiro de una comida de hoy para una o varias personas.

    Cada persona debe tener la comida autorizada para hoy (400 si no) y no
    haberla retirado (409). Fecha, hora y operador los asigna el servidor.
    No se registra nada si alguna persona falla.

    Args:
        datos (object): Cuerpo JSON recibido.
        usuario (User): Operador del Sector Comedor autenticado.

    Returns:
        tuple[dict, int]: Respuesta serializable y código HTTP.
    """
    entrada, errores = validar_entrega(datos)
    if errores:
        return {
            "error": "Los datos de la entrega son inválidos.",
            "errores": errores,
        }, 400

    responsable = find_personal_by_id(entrada["responsable_id"])
    if responsable is None or responsable.is_deleted or not responsable.estado:
        return {
            "error": "El responsable del retiro no existe o está inactivo.",
            "errores": {
                "responsable_id": "Debe ser una persona activa del sistema."
            },
        }, 400

    personas = entrada["personas"]
    solicitudes = bloquear_solicitudes_autorizadas(
        [persona["personal_id"] for persona in personas],
        entrada["tipo_comida_id"],
        date.today(),
    )
    # Una persona pedida desde dos sectores puede tener más de una solicitud.
    por_persona = {}
    for solicitud in solicitudes:
        por_persona.setdefault(solicitud.personal_id, []).append(solicitud)

    sin_autorizacion = {}
    entregadas = {}
    for indice, persona in enumerate(personas):
        clave = f"personas[{indice}]"
        propias = por_persona.get(persona["personal_id"], [])
        if not propias:
            sin_autorizacion[clave] = (
                "No tiene autorización vigente para esa comida hoy."
            )
        elif persona["tipo_menu_id"] not in {s.tipo_menu_id for s in propias}:
            sin_autorizacion[clave] = (
                "El menú no coincide con el autorizado."
            )
        elif any(s.entrega_id is not None for s in propias):
            entregadas[clave] = "La comida ya fue entregada."

    if sin_autorizacion:
        db.session.rollback()
        return {
            "error": "Hay personas sin autorización vigente para la comida.",
            "errores": {**sin_autorizacion, **entregadas},
        }, 400
    if entregadas:
        db.session.rollback()
        return {
            "error": "Hay personas que ya retiraron esa comida.",
            "errores": entregadas,
        }, 409

    try:
        entrega = Entrega(personal_id=responsable.id, usuario_id=usuario.id)
        db.session.add(entrega)
        db.session.flush()
        for solicitud in solicitudes:
            solicitud.entrega_id = entrega.id
        db.session.flush()
        resultado = _serializar_entrega(
            entrega,
            responsable,
            usuario,
            [
                (por_persona[persona["personal_id"]], persona["tipo_menu_id"])
                for persona in personas
            ],
        )
        db.session.commit()
        return {
            "message": "Entrega registrada correctamente.",
            "entrega": resultado,
        }, 201
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al registrar la entrega")
        return {
            "error": "Ocurrió un error interno al registrar la entrega."
        }, 500


def _serializar_persona(persona):
    """Datos de identificación de una persona del hospital."""
    return {
        "id": persona.id,
        "dni": persona.dni,
        "nombre": persona.nombre,
        "apellido": persona.apellido,
    }


def _serializar_entrega(entrega, responsable, usuario, retiros):
    """Convierte la entrega registrada con sus personas en JSON.

    `retiros` es una lista de (solicitudes de la persona, menú entregado);
    se informa la solicitud cuyo menú coincide con el entregado.
    """
    comida = retiros[0][0][0].pedido.tipo_comida
    db.session.refresh(entrega)
    entregadas = [
        (
            solicitudes,
            next(s for s in solicitudes if s.tipo_menu_id == tipo_menu_id),
        )
        for solicitudes, tipo_menu_id in retiros
    ]
    return {
        "id": entrega.id,
        "fecha": entrega.fecha.isoformat(),
        "tipo_comida": {"id": comida.id, "nombre": comida.nombre},
        "usuario": {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "apellido": usuario.apellido,
        },
        "responsable": _serializar_persona(responsable),
        "personas": [
            {
                **_serializar_persona(entregada.personal),
                "tipo_menu": {
                    "id": entregada.tipo_menu.id,
                    "nombre": entregada.tipo_menu.nombre,
                },
                "solicitud_ids": [s.id for s in solicitudes],
            }
            for solicitudes, entregada in entregadas
        ],
    }


def obtener_resumen_entregas(filtros):
    """Calcula totales autorizados vs. entregados y el detalle discriminado.

    Args:
        filtros (dict): Filtros validados.

    Returns:
        tuple[dict, int]: Respuesta estructurada y código HTTP 200.
    """
    filas = consultar_resumen_entregas(filtros)
    total_autorizadas = 0
    total_entregadas = 0
    discriminado = []

    for fila in filas:
        autorizadas = int(fila["autorizadas"])
        entregadas = int(fila["entregadas"])
        pendientes = autorizadas - entregadas
        total_autorizadas += autorizadas
        total_entregadas += entregadas

        item = {
            "tipo_comida": {
                "id": fila["tipo_comida_id"],
                "nombre": fila["tipo_comida_nombre"],
            },
            "tipo_menu": {
                "id": fila["tipo_menu_id"],
                "nombre": fila["tipo_menu_nombre"],
            },
            "autorizadas": autorizadas,
            "entregadas": entregadas,
            "pendientes": pendientes,
        }
        discriminado.append(item)

    total_pendientes = total_autorizadas - total_entregadas

    resumen = {
        "totales": {
            "autorizadas": total_autorizadas,
            "entregadas": total_entregadas,
            "pendientes": total_pendientes,
        },
        "discriminado": discriminado,
    }

    return resumen, 200
