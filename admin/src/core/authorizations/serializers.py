"""Serializadores de las respuestas de autorización."""

from datetime import timedelta

from core.authorizations import queries


def serializar_detalle_autorizacion(pedido_id):
    """Construye el detalle del pedido y sus cantidades por menú."""
    datos_pedido = queries.obtener_datos_generales_pedido(pedido_id)
    pedido, sector, tipo_comida, estado = datos_pedido

    solicitudes_por_id = {}
    filas = queries.obtener_detalle_para_autorizacion(pedido_id)
    for solicitud, persona, tipo_menu, autorizacion in filas:
        detalle = solicitudes_por_id.setdefault(
            solicitud.id,
            {
                "solicitud_id": solicitud.id,
                "persona": {
                    "id": persona.id,
                    "dni": persona.dni,
                    "nombre": persona.nombre,
                    "apellido": persona.apellido,
                },
                "tipo_menu": {"id": tipo_menu.id, "nombre": tipo_menu.nombre},
                "tipo_comida": {
                    "id": tipo_comida.id,
                    "nombre": tipo_comida.nombre,
                },
                "autorizacion": None,
            },
        )
        if autorizacion is not None:
            actual = detalle["autorizacion"]
            if actual is None or autorizacion.id > actual["id"]:
                detalle["autorizacion"] = {
                    "id": autorizacion.id,
                    "autorizada": autorizacion.autorizada,
                    "estado": (
                        "autorizada"
                        if autorizacion.autorizada
                        else "no_autorizada"
                    ),
                    "fecha": (
                        autorizacion.fecha_autorizacion.isoformat()
                        if autorizacion.fecha_autorizacion
                        else None
                    ),
                    "usuario_id": autorizacion.user_id,
                }

    solicitudes = list(solicitudes_por_id.values())
    conteos_menu = {}
    for solicitud in solicitudes:
        menu = solicitud["tipo_menu"]
        conteo = conteos_menu.setdefault(
            menu["id"],
            {
                "id": menu["id"],
                "nombre": menu["nombre"],
                "pedidas": 0,
                "autorizadas": 0,
                "no_autorizadas": 0,
                "pendientes": 0,
            },
        )
        conteo["pedidas"] += 1
        autorizacion = solicitud["autorizacion"]
        if autorizacion is None:
            conteo["pendientes"] += 1
        elif autorizacion["autorizada"]:
            conteo["autorizadas"] += 1
        else:
            conteo["no_autorizadas"] += 1

    total_autorizado = sum(
        item["autorizadas"] for item in conteos_menu.values()
    )
    total_no_autorizado = sum(
        item["no_autorizadas"] for item in conteos_menu.values()
    )
    total_pendiente = sum(item["pendientes"] for item in conteos_menu.values())
    por_menu = sorted(conteos_menu.values(), key=lambda item: item["nombre"])
    personas_autorizadas = [
        solicitud
        for solicitud in solicitudes
        if solicitud["autorizacion"] is not None
        and solicitud["autorizacion"]["autorizada"]
    ]

    return {
        "pedido": {
            "id": pedido.id,
            "fecha_pedido": pedido.fecha_pedido.isoformat(),
            "sector": {"id": sector.id, "nombre": sector.nombre},
            "tipo_comida": {
                "id": tipo_comida.id,
                "nombre": tipo_comida.nombre,
            },
            "estado": {"id": estado.id, "nombre": estado.nombre},
            "solicitudes": solicitudes,
            "personas_autorizadas": personas_autorizadas,
            "cantidades_pedidas": {
                "total": len(solicitudes),
                "por_comida": [
                    {
                        "id": tipo_comida.id,
                        "nombre": tipo_comida.nombre,
                        "cantidad": len(solicitudes),
                    }
                ],
                "por_tipo_menu": [
                    {
                        "id": item["id"],
                        "nombre": item["nombre"],
                        "cantidad": item["pedidas"],
                    }
                    for item in por_menu
                ],
            },
            "cantidades_autorizadas": {
                "total": total_autorizado,
                "no_autorizadas": total_no_autorizado,
                "pendientes": total_pendiente,
                "por_comida": [
                    {
                        "id": tipo_comida.id,
                        "nombre": tipo_comida.nombre,
                        "cantidad": total_autorizado,
                    }
                ],
                "por_tipo_menu": [
                    {
                        "id": item["id"],
                        "nombre": item["nombre"],
                        "cantidad": item["autorizadas"],
                        "no_autorizadas": item["no_autorizadas"],
                        "pendientes": item["pendientes"],
                    }
                    for item in por_menu
                ],
            },
        }
    }


def serializar_listado_autorizaciones(
    pedidos, resumenes, fechas, pagina, por_pagina, total, hoy
):
    """Serializa pedidos paginados y períodos con pedidos registrados.

    `hoy` es la fecha del servidor: los pedidos anteriores son de solo
    lectura.
    """
    resumen_por_pedido = {}
    for fila in resumenes:
        (
            pedido_id,
            comida_id,
            comida_nombre,
            menu_id,
            menu_nombre,
            cantidad_pedida,
            cantidad_autorizada,
            cantidad_no_autorizada,
            cantidad_revisada,
            cantidad_regular,
            cantidad_excepcion,
        ) = fila
        resumen = resumen_por_pedido.setdefault(
            pedido_id,
            {
                "pedidas": 0,
                "regulares": 0,
                "excepciones": 0,
                "autorizadas": 0,
                "no_autorizadas": 0,
                "revisadas": 0,
                "por_comida": {},
                "por_menu": [],
            },
        )
        resumen["pedidas"] += cantidad_pedida
        resumen["regulares"] += cantidad_regular
        resumen["excepciones"] += cantidad_excepcion
        resumen["autorizadas"] += cantidad_autorizada
        resumen["no_autorizadas"] += cantidad_no_autorizada
        resumen["revisadas"] += cantidad_revisada
        resumen["por_comida"][comida_id] = {
            "id": comida_id,
            "nombre": comida_nombre,
            "cantidad": cantidad_pedida,
        }
        resumen["por_menu"].append(
            {
                "id": menu_id,
                "nombre": menu_nombre,
                "cantidad": cantidad_pedida,
                "autorizadas": cantidad_autorizada,
                "no_autorizadas": cantidad_no_autorizada,
                "pendientes": cantidad_pedida - cantidad_revisada,
            }
        )

    pedidos_json = []
    for pedido, sector, tipo_comida, estado in pedidos:
        resumen = resumen_por_pedido[pedido.id]
        cantidad_pedida = resumen["pedidas"]
        revisado = resumen["revisadas"] > 0
        cantidades_autorizadas = None
        if revisado:
            pendientes = cantidad_pedida - resumen["revisadas"]
            cantidades_autorizadas = {
                "total": resumen["autorizadas"],
                "no_autorizadas": resumen["no_autorizadas"],
                "pendientes": pendientes,
                "por_comida": [
                    {
                        "id": tipo_comida.id,
                        "nombre": tipo_comida.nombre,
                        "cantidad": resumen["autorizadas"],
                    }
                ],
                "por_tipo_menu": [
                    {
                        "id": menu["id"],
                        "nombre": menu["nombre"],
                        "cantidad": menu["autorizadas"],
                        "no_autorizadas": menu["no_autorizadas"],
                        "pendientes": menu["pendientes"],
                    }
                    for menu in resumen["por_menu"]
                ],
            }
        pedidos_json.append(
            {
                "id": pedido.id,
                "fecha_pedido": pedido.fecha_pedido.isoformat(),
                "solo_lectura": pedido.fecha_pedido.date() < hoy,
                "sector": {"id": sector.id, "nombre": sector.nombre},
                "tipo_comida": {
                    "id": tipo_comida.id,
                    "nombre": tipo_comida.nombre,
                },
                "estado": {"id": estado.id, "nombre": estado.nombre},
                "cantidades_pedidas": {
                    "total": cantidad_pedida,
                    "regulares": resumen["regulares"],
                    "excepciones": resumen["excepciones"],
                    "por_comida": list(resumen["por_comida"].values()),
                    "por_tipo_menu": [
                        {
                            "id": menu["id"],
                            "nombre": menu["nombre"],
                            "cantidad": menu["cantidad"],
                        }
                        for menu in resumen["por_menu"]
                    ],
                },
                "cantidades_autorizadas": cantidades_autorizadas,
            }
        )

    fechas_iso = [fecha.isoformat() for fecha in fechas]
    semanas = {}
    for fecha in fechas:
        inicio_semana = fecha - timedelta(days=fecha.weekday())
        semanas.setdefault(inicio_semana, []).append(fecha.isoformat())
    semanas_iso = [
        {
            "fecha_desde": inicio.isoformat(),
            "fecha_hasta": (inicio + timedelta(days=6)).isoformat(),
            "fechas_con_pedidos": dias,
        }
        for inicio, dias in sorted(semanas.items())
    ]

    return {
        "pedidos": pedidos_json,
        "fechas_disponibles": fechas_iso,
        "semanas_disponibles": semanas_iso,
        "paginacion": {
            "total": total,
            "pagina": pagina,
            "por_pagina": por_pagina,
            "total_paginas": max(1, (total + por_pagina - 1) // por_pagina),
        },
    }
