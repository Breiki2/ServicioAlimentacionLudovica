"""Servicios de autorización y rechazo de pedidos."""

import logging
from datetime import date, datetime, timezone

from sqlalchemy import func

from core.authorizations import queries
from core.authorizations.serializers import (
    serializar_detalle_autorizacion,
    serializar_listado_autorizaciones,
)
from core.authorizations.validators import (
    validar_decisiones_autorizacion,
    validar_rechazo,
    validar_version_pedido,
)
from core.configuracion.services import obtener_elementos_por_pagina
from core.database import db
from core.models import Autorizacion


_LOGGER = logging.getLogger(__name__)


def listar_pedidos_autorizacion(filtros, pagina):
    """Devuelve pedidos pendientes/revisados con filtros y paginación."""
    por_pagina = obtener_elementos_por_pagina()
    pedidos, total = queries.listar_pedidos_para_autorizacion(
        filtros,
        pagina,
        por_pagina,
    )
    pedido_ids = [pedido.id for pedido, _, _ in pedidos]
    resumenes = queries.resumir_solicitudes_por_pedido(pedido_ids)
    fechas = queries.listar_fechas_con_pedidos(filtros)
    resultado = serializar_listado_autorizaciones(
        pedidos,
        resumenes,
        fechas,
        pagina,
        por_pagina,
        total,
        date.today(),
    )
    return resultado, 200


def listar_fechas_autorizacion(filtros):
    """Devuelve los días del rango con pedidos y sus cantidades por estado."""
    claves = {
        "confirmado": "pendientes",
        "autorizado": "autorizados",
        "rechazado": "rechazados",
    }
    dias = {}
    for fecha, estado, cantidad in queries.contar_pedidos_por_fecha_y_estado(
        filtros
    ):
        dia = dias.setdefault(
            fecha,
            {"pendientes": 0, "autorizados": 0, "rechazados": 0},
        )
        dia[claves[estado]] += cantidad
    return {
        "hoy": date.today().isoformat(),
        "fechas": [
            {"fecha": fecha.isoformat(), **cantidades}
            for fecha, cantidades in sorted(dias.items())
        ],
    }, 200


def rechazar_pedido(request_id, datos, usuario):
    """Rechaza un pedido completo con motivo y conserva su historial.

    Devuelve 404 si el pedido no existe; 409 si ya fue autorizado o
    rechazado, si no está confirmado o si es de un día anterior; 400 si
    falta el motivo; y 200 con el detalle del pedido al registrarlo.
    """
    pedido = queries.obtener_pedido_activo(request_id, bloquear=True)
    if pedido is None:
        return {"error": "El pedido no existe."}, 404

    estado_actual = (pedido.Estado.nombre or "").strip().casefold()
    tiene_aprobaciones = queries.pedido_tiene_autorizaciones_positivas(
        pedido.id
    )
    if estado_actual == "autorizado" or tiene_aprobaciones:
        return {"error": "No se puede rechazar un pedido ya autorizado."}, 409
    if estado_actual == "rechazado":
        return {"error": "El pedido ya fue rechazado."}, 409
    if estado_actual != "confirmado":
        return {"error": "Solo se pueden rechazar pedidos confirmados."}, 409
    if pedido.fecha_pedido < date.today():
        return {
            "error": "No se pueden rechazar pedidos de días anteriores."
        }, 409

    motivo, errores = validar_rechazo(datos)
    # La versión es opcional al rechazar; si llega, debe coincidir (enunciado: 409 si cambió).
    version = None
    if isinstance(datos, dict) and "fecha_modificacion" in datos:
        version, errores_version = validar_version_pedido(datos)
        errores.update(errores_version)
    if errores:
        return {"error": "El motivo del rechazo es inválido.", "errores": errores}, 400
    if version is not None and not _misma_version(pedido.fecha_modificacion, version):
        return {
            "error": (
                "El pedido cambió mientras lo revisabas. "
                "Volvé a cargarlo antes de rechazar."
            ),
            "fecha_modificacion": _iso(pedido.fecha_modificacion),
        }, 409

    estado_rechazado = queries.obtener_estado_por_nombre("rechazado")
    if estado_rechazado is None:
        return {"error": "No está configurado el estado Rechazado."}, 500

    try:
        pedido.estado_id = estado_rechazado.id
        pedido.motivo_rechazo = motivo
        pedido.fecha_modificacion = func.now()
        fecha_rechazo = datetime.now()
        # Se agrega una decisión nueva por solicitud: las anteriores quedan
        # como historial, igual que al autorizar.
        for solicitud in queries.listar_solicitudes_activas(pedido.id):
            db.session.add(Autorizacion(
                solicitud_id=solicitud.id,
                autorizada=False,
                fecha_autorizacion=fecha_rechazo,
                user_id=usuario.id,
            ))
        db.session.flush()
        detalle = serializar_detalle_autorizacion(pedido.id)
        db.session.commit()
        return {"message": "Pedido rechazado correctamente.", **detalle}, 200
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al rechazar el pedido %s", request_id)
        return {
            "error": "Ocurrió un error interno al rechazar el pedido."
        }, 500


def obtener_detalle_pedido_autorizacion(request_id):
    """Devuelve el detalle de autorización o 404 si el pedido no existe."""
    pedido = queries.obtener_pedido_activo(request_id)
    if pedido is None:
        return {"error": "El pedido no existe."}, 404
    return serializar_detalle_autorizacion(pedido.id), 200


def _iso(momento):
    """Serializa una fecha y hora opcional."""
    return momento.isoformat() if momento else None


def _misma_version(actual, recibida):
    """Compara la versión del pedido como instante, sin depender del texto.

    PostgreSQL devuelve fechas con zona horaria; SQLite, sin zona y en UTC.
    shortcut: en SQLite func.now() tiene precisión de segundos y dos escrituras
    en el mismo segundo comparten versión; PostgreSQL usa microsegundos.
    """
    if actual is None:
        return False
    if actual.tzinfo is None:
        actual = actual.replace(tzinfo=timezone.utc)
    return actual == recibida


def autorizar_pedido(request_id, datos, usuario):
    """Registra una decisión nominada para cada solicitud de un pedido."""
    pedido = queries.obtener_pedido_activo(request_id, bloquear=True)
    if pedido is None:
        return {"error": "El pedido no existe."}, 404

    estado_actual = (pedido.Estado.nombre or "").strip().casefold()
    if estado_actual in {"autorizado", "rechazado"} or (
        queries.pedido_tiene_autorizaciones_positivas(pedido.id)
    ):
        return {"error": "El pedido ya fue autorizado o rechazado."}, 409
    if estado_actual != "confirmado":
        return {"error": "Solo se pueden autorizar pedidos confirmados."}, 409
    if pedido.fecha_pedido < date.today():
        return {
            "error": "No se pueden autorizar pedidos de días anteriores."
        }, 409

    decisiones, errores = validar_decisiones_autorizacion(datos)
    version, errores_version = validar_version_pedido(datos)
    errores.update(errores_version)
    if errores:
        return {
            "error": "Las decisiones de autorización son inválidas.",
            "errores": errores,
        }, 400
    if not _misma_version(pedido.fecha_modificacion, version):
        return {
            "error": (
                "El pedido cambió mientras lo revisabas. "
                "Volvé a cargarlo antes de autorizar."
            ),
            "fecha_modificacion": _iso(pedido.fecha_modificacion),
        }, 409

    solicitudes = queries.listar_solicitudes_activas(pedido.id)
    ids_pedido = {solicitud.id for solicitud in solicitudes}
    ids_recibidos = {decision["solicitud_id"] for decision in decisiones}
    ids_ajenos = sorted(ids_recibidos - ids_pedido)
    if ids_ajenos:
        return {
            "error": "Hay solicitudes que no pertenecen al pedido.",
            "solicitudes": ids_ajenos,
        }, 400

    ids_faltantes = sorted(ids_pedido - ids_recibidos)
    if ids_faltantes:
        return {
            "error": (
                "Debe indicarse una decisión para cada solicitud del pedido."
            ),
            "solicitudes": ids_faltantes,
        }, 400
    if not solicitudes:
        return {"error": "El pedido no tiene solicitudes para autorizar."}, 409

    estado_autorizado = queries.obtener_estado_por_nombre("autorizado")
    if estado_autorizado is None:
        return {"error": "No está configurado el estado Autorizado."}, 500

    try:
        fecha_autorizacion = datetime.now()
        decisiones_por_id = {
            decision["solicitud_id"]: decision["autorizada"]
            for decision in decisiones
        }
        for solicitud in solicitudes:
            db.session.add(
                Autorizacion(
                    solicitud_id=solicitud.id,
                    autorizada=decisiones_por_id[solicitud.id],
                    fecha_autorizacion=fecha_autorizacion,
                    user_id=usuario.id,
                )
            )
        pedido.estado_id = estado_autorizado.id
        # Nueva versión aunque el estado no cambie (por ejemplo, al corregir).
        pedido.fecha_modificacion = func.now()
        db.session.flush()
        detalle = serializar_detalle_autorizacion(pedido.id)
        db.session.commit()
        return {
            "message": "Pedido autorizado correctamente.",
            **detalle,
        }, 200
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al autorizar el pedido %s", request_id)
        return {
            "error": "Ocurrió un error interno al autorizar el pedido."
        }, 500
