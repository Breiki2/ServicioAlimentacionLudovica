"""Serializadores de respuestas de autorizacion."""

from datetime import datetime, timedelta

from core.authorizations import queries
from core.authorizations.horarios import comidas_en_servicio
from core.constants import ZONA_HOSPITAL


def _ultima_autorizacion(actual, autorizacion):
    if autorizacion is None or (actual is not None and actual["id"] >= autorizacion.id):
        return actual
    return {
        "id": autorizacion.id,
        "autorizada": autorizacion.autorizada,
        "estado": "autorizada" if autorizacion.autorizada else "no_autorizada",
        "fecha": autorizacion.fecha_autorizacion.isoformat() if autorizacion.fecha_autorizacion else None,
        "usuario_id": autorizacion.user_id,
    }


def serializar_detalle_autorizacion(pedido_id):
    """Construye el detalle de todas las comidas de un pedido."""
    datos_pedido = queries.obtener_datos_generales_pedido(pedido_id)
    pedido, sector, estado = datos_pedido
    bloqueadas = (
        comidas_en_servicio(pedido.fecha_pedido)
        if estado.nombre.strip().casefold() == "autorizado" else set()
    )
    solicitudes_por_id = {}
    for solicitud, persona, tipo_menu, tipo_comida, autorizacion in queries.obtener_detalle_para_autorizacion(pedido_id):
        detalle = solicitudes_por_id.setdefault(solicitud.id, {
            "solicitud_id": solicitud.id,
            "persona": {"id": persona.id, "dni": persona.dni, "nombre": persona.nombre, "apellido": persona.apellido},
            "tipo_menu": {"id": tipo_menu.id, "nombre": tipo_menu.nombre},
            "tipo_comida": {"id": tipo_comida.id, "nombre": tipo_comida.nombre},
            "condicion": None if solicitud.estado is None else ("excepcion" if solicitud.estado else "regular"),
            "entregada": solicitud.entrega_id is not None,
            "correccion_bloqueada": tipo_comida.nombre.strip().casefold() in bloqueadas,
            "autorizacion": None,
        })
        detalle["autorizacion"] = _ultima_autorizacion(detalle["autorizacion"], autorizacion)

    solicitudes = list(solicitudes_por_id.values())
    conteos_menu = {}
    conteos_comida = {}
    for solicitud in solicitudes:
        menu = solicitud["tipo_menu"]
        comida = solicitud["tipo_comida"]
        conteo = conteos_menu.setdefault(menu["id"], {"id": menu["id"], "nombre": menu["nombre"], "pedidas": 0, "autorizadas": 0, "no_autorizadas": 0, "pendientes": 0})
        conteo["pedidas"] += 1
        conteos_comida.setdefault(comida["id"], {"id": comida["id"], "nombre": comida["nombre"], "pedidas": 0, "autorizadas": 0})["pedidas"] += 1
        autorizacion = solicitud["autorizacion"]
        if autorizacion is None:
            conteo["pendientes"] += 1
        elif autorizacion["autorizada"]:
            conteo["autorizadas"] += 1
            conteos_comida[comida["id"]]["autorizadas"] += 1
        else:
            conteo["no_autorizadas"] += 1

    por_menu = sorted(conteos_menu.values(), key=lambda item: item["nombre"])
    por_comida = sorted(conteos_comida.values(), key=lambda item: item["nombre"])
    total_autorizado = sum(item["autorizadas"] for item in por_menu)
    total_no_autorizado = sum(item["no_autorizadas"] for item in por_menu)
    total_pendiente = sum(item["pendientes"] for item in por_menu)
    primera_comida = por_comida[0] if por_comida else None

    return {"pedido": {
        "id": pedido.id,
        "fecha_pedido": pedido.fecha_pedido.isoformat(),
        # Versión del pedido: el portal la reenvía al autorizar para detectar cambios.
        "fecha_modificacion": pedido.fecha_modificacion.isoformat() if pedido.fecha_modificacion else None,
        "solo_lectura": pedido.fecha_pedido < datetime.now(ZONA_HOSPITAL).date(),
        "tiene_entregas": any(solicitud["entregada"] for solicitud in solicitudes),
        "sector": {"id": sector.id, "nombre": sector.nombre},
        "tipo_comida": primera_comida,
        "comidas": por_comida,
        "estado": {"id": estado.id, "nombre": estado.nombre},
        "motivo_rechazo": pedido.motivo_rechazo,
        "solicitudes": solicitudes,
        "cantidades_pedidas": {
            "total": len(solicitudes),
            "por_comida": [{"id": item["id"], "nombre": item["nombre"], "cantidad": item["pedidas"]} for item in por_comida],
            "por_tipo_menu": [{"id": item["id"], "nombre": item["nombre"], "cantidad": item["pedidas"]} for item in por_menu],
        },
        "cantidades_autorizadas": {
            "total": total_autorizado,
            "no_autorizadas": total_no_autorizado,
            "pendientes": total_pendiente,
            "por_comida": [{"id": item["id"], "nombre": item["nombre"], "cantidad": item["autorizadas"]} for item in por_comida],
            "por_tipo_menu": [{"id": item["id"], "nombre": item["nombre"], "cantidad": item["autorizadas"], "no_autorizadas": item["no_autorizadas"], "pendientes": item["pendientes"]} for item in por_menu],
        },
    }}


def _resumen_vacio():
    """Acumulador de cantidades de un pedido del listado."""
    return {
        "pedidas": 0, "regulares": 0, "excepciones": 0, "autorizadas": 0,
        "no_autorizadas": 0, "revisadas": 0, "por_comida": {}, "por_menu": {},
    }


def serializar_listado_autorizaciones(pedidos, resumenes, fechas, pagina, por_pagina, total, hoy):
    """Serializa pedidos y sus totales por comida y menu."""
    resumen_por_pedido = {}
    for fila in resumenes:
        pedido_id, comida_id, comida_nombre, menu_id, menu_nombre, pedidas, autorizadas, no_autorizadas, revisadas, regulares, excepciones = fila
        resumen = resumen_por_pedido.setdefault(pedido_id, _resumen_vacio())
        resumen["pedidas"] += pedidas or 0
        resumen["regulares"] += regulares or 0
        resumen["excepciones"] += excepciones or 0
        resumen["autorizadas"] += autorizadas or 0
        resumen["no_autorizadas"] += no_autorizadas or 0
        resumen["revisadas"] += revisadas or 0
        # Cada fila es comida + menú: se acumula por comida y por menú.
        comida = resumen["por_comida"].setdefault(
            comida_id,
            {"id": comida_id, "nombre": comida_nombre, "cantidad": 0, "autorizadas": 0},
        )
        comida["cantidad"] += pedidas or 0
        comida["autorizadas"] += autorizadas or 0
        menu = resumen["por_menu"].setdefault(
            menu_id,
            {"id": menu_id, "nombre": menu_nombre, "cantidad": 0, "autorizadas": 0, "no_autorizadas": 0, "pendientes": 0},
        )
        menu["cantidad"] += pedidas or 0
        menu["autorizadas"] += autorizadas or 0
        menu["no_autorizadas"] += no_autorizadas or 0
        menu["pendientes"] += (pedidas or 0) - (revisadas or 0)

    pedidos_json = []
    for pedido, sector, estado, nombre, apellido, dni in pedidos:
        resumen = resumen_por_pedido.get(pedido.id, _resumen_vacio())
        comidas = [
            {"id": item["id"], "nombre": item["nombre"], "cantidad": item["cantidad"]}
            for item in resumen["por_comida"].values()
        ]
        menus = sorted(resumen["por_menu"].values(), key=lambda item: item["nombre"])
        primera = comidas[0] if comidas else None
        cantidades_autorizadas = None
        if resumen["revisadas"]:
            cantidades_autorizadas = {
                "total": resumen["autorizadas"],
                "no_autorizadas": resumen["no_autorizadas"],
                "pendientes": resumen["pedidas"] - resumen["revisadas"],
                "por_comida": [
                    {"id": item["id"], "nombre": item["nombre"], "cantidad": item["autorizadas"]}
                    for item in resumen["por_comida"].values()
                ],
                "por_tipo_menu": [
                    {"id": item["id"], "nombre": item["nombre"], "cantidad": item["autorizadas"], "no_autorizadas": item["no_autorizadas"], "pendientes": item["pendientes"]}
                    for item in menus
                ],
            }
        pedidos_json.append({
            "id": pedido.id,
            "fecha_pedido": pedido.fecha_pedido.isoformat(),
            "solo_lectura": pedido.fecha_pedido < hoy,
            "sector": {"id": sector.id, "nombre": sector.nombre},
            "tipo_comida": primera,
            "comidas": comidas,
            "estado": {"id": estado.id, "nombre": estado.nombre},
            "persona_referencia": {"nombre": nombre, "apellido": apellido, "dni": dni},
            "cantidades_pedidas": {
                "total": resumen["pedidas"],
                "regulares": resumen["regulares"],
                "excepciones": resumen["excepciones"],
                "por_comida": comidas,
                "por_tipo_menu": [
                    {"id": item["id"], "nombre": item["nombre"], "cantidad": item["cantidad"]}
                    for item in menus
                ],
            },
            "cantidades_autorizadas": cantidades_autorizadas,
        })

    semanas = {}
    for fecha in fechas:
        inicio = fecha - timedelta(days=fecha.weekday())
        semanas.setdefault(inicio, []).append(fecha.isoformat())
    return {
        "pedidos": pedidos_json,
        "fechas_disponibles": [fecha.isoformat() for fecha in fechas],
        "semanas_disponibles": [{"fecha_desde": inicio.isoformat(), "fecha_hasta": (inicio + timedelta(days=6)).isoformat(), "fechas_con_pedidos": dias} for inicio, dias in sorted(semanas.items())],
        "paginacion": {"total": total, "pagina": pagina, "por_pagina": por_pagina, "total_paginas": max(1, (total + por_pagina - 1) // por_pagina)},
    }
