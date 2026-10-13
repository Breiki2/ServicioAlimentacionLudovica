"""Serializadores de las respuestas de autorización."""

from core.authorizations import queries


def serializar_pedido_autorizado(pedido_id):
    """Construye el pedido actualizado con decisiones y cantidades."""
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
            },
        )
        conteo["pedidas"] += 1
        if solicitud["autorizacion"]["autorizada"]:
            conteo["autorizadas"] += 1

    total_autorizado = sum(
        1
        for solicitud in solicitudes
        if solicitud["autorizacion"]["autorizada"]
    )
    por_menu = sorted(conteos_menu.values(), key=lambda item: item["nombre"])
    personas_autorizadas = [
        solicitud
        for solicitud in solicitudes
        if solicitud["autorizacion"]["autorizada"]
    ]

    return {
        "message": "Pedido autorizado correctamente.",
        "pedido": {
            "id": pedido.id,
            "fecha_pedido": pedido.fecha_pedido.isoformat(),
            "sector": {"id": sector.id, "nombre": sector.nombre},
            "tipo_comida": {"id": tipo_comida.id, "nombre": tipo_comida.nombre},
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
                "no_autorizadas": len(solicitudes) - total_autorizado,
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
                    }
                    for item in por_menu
                ],
            },
        },
    }
