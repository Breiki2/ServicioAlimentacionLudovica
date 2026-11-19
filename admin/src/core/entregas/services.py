"""Servicios para registrar retiros multi-comida de forma atomica."""

import logging
from datetime import date, datetime, timedelta

from core.comidas_autorizadas.queries import bloquear_solicitudes_autorizadas
from core.configuracion.services import (
    obtener_elementos_por_pagina,
    serializar_configuracion,
)
from core.database import db
from core.entregas import queries
from core.entregas.validators import validar_entrega
from core.models import Entrega, TipoComida
from core.personal.queries import find_personal_by_id

_LOGGER = logging.getLogger(__name__)


def _fecha_operativa_comida(tipo_comida_id, ahora=None):
    """Calcula la fecha operativa de una comida contemplando turnos nocturnos.

    Si el horario configurado cruza la medianoche (`inicio > fin`) y la hora
    actual es anterior a `fin`, la comida corresponde al día calendario previo.

    Args:
        tipo_comida_id (int): Identificador del tipo de comida.
        ahora (datetime | None): Fecha y hora de referencia local.

    Returns:
        date: Fecha de pedido sobre la cual buscar autorizaciones vigentes.
    """
    ahora = ahora or datetime.now()
    comida = db.session.get(TipoComida, tipo_comida_id)
    if comida is None:
        return ahora.date()
    clave = comida.nombre.strip().lower()
    horarios = serializar_configuracion().get("horarios_comida", {})
    rango = horarios.get(clave)
    if not rango:
        return ahora.date()
    inicio, fin = rango["inicio"], rango["fin"]
    if inicio > fin and ahora.strftime("%H:%M") < fin:
        return (ahora - timedelta(days=1)).date()
    return ahora.date()


def _datos_persona(persona):
    return {"id": persona.id, "dni": persona.dni, "nombre": persona.nombre, "apellido": persona.apellido}


def _responsable(entrada, personas):
    responsable = entrada.get("responsable")
    if responsable is None and len({item["personal_id"] for item in personas}) == 1:
        responsable = {"personal_id": personas[0]["personal_id"]}
    if responsable is None:
        return None, {"responsable": "El responsable es obligatorio."}
    if "personal_id" in responsable:
        persona = find_personal_by_id(responsable["personal_id"])
        if persona is None or persona.is_deleted or not persona.estado:
            return None, {"responsable.personal_id": "Debe ser una persona activa."}
        return {"personal_id": persona.id, **_datos_persona(persona)}, None
    return {"personal_id": None, "id": None, "dni": responsable["dni"], "nombre": responsable["nombre"], "apellido": responsable["apellido"]}, None


def _agrupar_personas(solicitudes):
    agrupadas = {}
    for solicitud in solicitudes:
        persona = solicitud.personal
        item = agrupadas.setdefault(persona.id, {"id": persona.id, "dni": persona.dni, "nombre": persona.nombre, "apellido": persona.apellido, "comidas": []})
        item["comidas"].append({"solicitud_id": solicitud.id, "tipo_comida": {"id": solicitud.tipo_comida.id, "nombre": solicitud.tipo_comida.nombre}, "tipo_menu": {"id": solicitud.tipo_menu.id, "nombre": solicitud.tipo_menu.nombre}})
    return list(agrupadas.values())


def _serializar_entrega(entrega, usuario=None, solicitudes=None):
    solicitudes = list(solicitudes if solicitudes is not None else entrega.solicitudes)
    return {
        "id": entrega.id,
        "fecha": entrega.fecha.isoformat(),
        "usuario": {"nombre": usuario.nombre, "apellido": usuario.apellido} if usuario else ({"nombre": entrega.usuario.nombre, "apellido": entrega.usuario.apellido} if entrega.usuario else None),
        "responsable": {"id": entrega.personal_id, "dni": entrega.responsable_dni, "nombre": entrega.responsable_nombre, "apellido": entrega.responsable_apellido},
        "personas": _agrupar_personas(solicitudes),
    }


def registrar_entrega(datos, usuario):
    """Registra todas las comidas seleccionadas en una sola transaccion."""
    entrada, errores = validar_entrega(datos)
    if errores:
        return {"error": "Los datos de la entrega son invalidos.", "errores": errores}, 400
    seleccionadas = entrada["personas"]
    por_comida = {}
    for item in seleccionadas:
        por_comida.setdefault(item["tipo_comida_id"], []).append(item["personal_id"])
    solicitudes = []
    errores_operacion = {}
    for comida_id in sorted(por_comida):
        filas = bloquear_solicitudes_autorizadas(
            sorted(set(por_comida[comida_id])),
            comida_id,
            _fecha_operativa_comida(comida_id),
            entrada.get("pedido_id"),
        )
        por_persona = {}
        for solicitud in filas:
            por_persona.setdefault(solicitud.personal_id, []).append(solicitud)
        for personal_id in sorted(set(por_comida[comida_id])):
            candidatas = por_persona.get(personal_id, [])
            clave = f"persona_{personal_id}_comida_{comida_id}"
            if len(candidatas) > 1:
                errores_operacion[clave] = "Hay mas de una autorizacion para esa comida."
            elif not candidatas:
                errores_operacion[clave] = "No tiene autorizacion vigente para esa comida hoy."
            elif candidatas[0].entrega_id is not None:
                errores_operacion[clave] = "La comida ya fue entregada."
            else:
                solicitudes.append(candidatas[0])
    if errores_operacion:
        db.session.rollback()
        status = 409 if any("ya fue entregada" in mensaje for mensaje in errores_operacion.values()) else 400
        return {"error": "No se pudo registrar el retiro.", "errores": errores_operacion}, status
    responsable, error_responsable = _responsable(entrada, seleccionadas)
    if error_responsable:
        db.session.rollback()
        return {"error": "El responsable no es valido.", "errores": error_responsable}, 400
    try:
        entrega = Entrega(personal_id=responsable["personal_id"], responsable_dni=str(responsable["dni"]), responsable_nombre=responsable["nombre"], responsable_apellido=responsable["apellido"], usuario_id=usuario.id)
        db.session.add(entrega)
        db.session.flush()
        for solicitud in solicitudes:
            solicitud.entrega_id = entrega.id
        db.session.flush()
        resultado = _serializar_entrega(entrega, usuario, solicitudes)
        db.session.commit()
        return {"message": "Entrega registrada correctamente.", "entrega": resultado}, 201
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al registrar la entrega")
        return {"error": "Ocurrio un error interno al registrar la entrega."}, 500


def obtener_resumen_entregas(filtros):
    """Calcula autorizadas, entregadas y pendientes por comida y menu."""
    filas = queries.consultar_resumen_entregas(filtros)
    discriminado = []
    for fila in filas:
        autorizadas = int(fila["autorizadas"])
        entregadas = int(fila["entregadas"])
        discriminado.append({"tipo_comida": {"id": fila["tipo_comida_id"], "nombre": fila["tipo_comida_nombre"]}, "tipo_menu": {"id": fila["tipo_menu_id"], "nombre": fila["tipo_menu_nombre"]}, "autorizadas": autorizadas, "entregadas": entregadas, "pendientes": autorizadas - entregadas})
    return {"totales": {"autorizadas": sum(item["autorizadas"] for item in discriminado), "entregadas": sum(item["entregadas"] for item in discriminado), "pendientes": sum(item["pendientes"] for item in discriminado)}, "discriminado": discriminado}, 200


def obtener_detalle_entrega(delivery_id):
    entrega = queries.obtener_entrega(delivery_id)
    if entrega is None:
        return {"error": "Entrega no encontrada."}, 404
    return {"entrega": _serializar_entrega(entrega)}, 200


def serializar_entrega(entrega):
    """Serializa una entrega con todos sus receptores y comidas."""
    personas = _agrupar_personas(entrega.solicitudes)
    comidas = sorted({(solicitud.tipo_comida.id, solicitud.tipo_comida.nombre) for solicitud in entrega.solicitudes})
    return {"id": entrega.id, "fecha": entrega.fecha.isoformat(), "comidas": [{"id": comida_id, "nombre": nombre} for comida_id, nombre in comidas], "cantidad_solicitudes": len(entrega.solicitudes), "entregado_a": [{"id": persona["id"], "nombre": persona["nombre"], "apellido": persona["apellido"]} for persona in personas]}


def listar_entregas(filtros, usuario):
    """Lista entregas agrupadas por responsable."""
    filtros = dict(filtros)
    if usuario.rol.nombre == "Sector Comedor" and filtros["fecha"] is None:
        filtros["fecha"] = date.today()
    pagina = filtros.pop("pagina")
    por_pagina = obtener_elementos_por_pagina()
    entregas, total = queries.listar_entregas(filtros, pagina, por_pagina)
    responsables = {}
    for entrega in entregas:
        clave = entrega.personal_id or f"externo:{entrega.responsable_dni}"
        grupo = responsables.setdefault(clave, {"responsable": {"id": entrega.personal_id, "dni": entrega.responsable_dni, "nombre": entrega.responsable_nombre, "apellido": entrega.responsable_apellido}, "entregas": []})
        grupo["entregas"].append(serializar_entrega(entrega))
    return {"responsables": list(responsables.values()), "paginacion": {"total": total, "pagina": pagina, "por_pagina": por_pagina, "total_paginas": max(1, (total + por_pagina - 1) // por_pagina)}}, 200
