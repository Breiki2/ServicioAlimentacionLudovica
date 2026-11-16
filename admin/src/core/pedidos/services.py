"""Reglas de negocio para la creación y gestión de pedidos nominados."""

import logging
from calendar import monthrange
from datetime import date, datetime, time, timedelta

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from core.configuracion.services import obtener_elementos_por_pagina
from core.database import db
from core.models import Pedido, ProgramacionPedido, Solicitud
from core.pedidos import queries
from core.pedidos.validators import (
    ID_MAX,
    validar_datos_pedido,
    validar_reemplazo_pedido,
)


_LOGGER = logging.getLogger(__name__)
MAX_FECHAS_PROGRAMACION = 366
ESTADO_SOLICITUD_REGULAR = False
ESTADO_SOLICITUD_EXCEPCION = True


def delete_pedido(request_id, usuario):
    """Elimina un pedido si pertenece al sector del Jefe autenticado."""
    sector = queries.obtener_sector_activo_de_jefe(usuario.id)
    if sector is None:
        return {"error": "El Jefe de Servicio no tiene un sector activo."}, 403

    pedido = queries.obtener_pedido_por_id(request_id, bloquear=True)
    if pedido is None:
        return {"error": "El pedido no existe."}, 404
    if pedido.sector_id != sector.id:
        return {"error": "El pedido no pertenece a tu sector."}, 403
    if pedido.Estado.nombre.strip().casefold() != "confirmado":
        return {"error": "Solo se pueden eliminar pedidos confirmados."}, 409

    if queries.pedido_tiene_historial(pedido.id):
        return {
            "error": "No se puede eliminar un pedido con autorizaciones o entregas."
        }, 409

    solicitudes = queries.obtener_solicitudes_por_pedido(pedido.id)
    try:
        for solicitud in solicitudes:
            solicitud.delete()
        db.session.flush()
        pedido.delete()
        db.session.commit()
        return {"message": "Pedido eliminado correctamente."}, 200
    except IntegrityError:
        db.session.rollback()
        _LOGGER.exception("Conflicto de integridad al eliminar el pedido %s", pedido.id)
        return {
            "error": "No se puede eliminar el pedido porque tiene registros asociados."
        }, 409
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al eliminar el pedido %s", pedido.id)
        return {"error": "Ocurrió un error interno al eliminar el pedido."}, 500

def obtener_pedidos(usuario, filtros, pagina=1):
    """Lista los pedidos del sector del Jefe de Servicio autenticado.

    Args:
        usuario (User): Jefe de Servicio autenticado; el sector se toma de él.
        filtros (dict): Filtros ya validados del listado.
        pagina (int): Número de página.

    Returns:
        tuple[dict, int]: Pedidos, totales por comida y menú y datos de
            paginación con 200, o un error con 403 si el Jefe no tiene un
            sector activo.
    """
    sector = queries.obtener_sector_activo_de_jefe(usuario.id)
    if sector is None:
        return (
            {"error": "El Jefe de Servicio no tiene un sector activo asociado."},
            403,
        )
    por_pagina = obtener_elementos_por_pagina()
    pedidos, total, total_solicitudes, por_comida, por_menu = (
        queries.listar_pedidos_por_sector(
            sector.id,
            filtros,
            pagina,
            por_pagina,
        )
    )
    pedidos_json = []
    for pedido, comida_id, comida_nombre, estado_id, estado_nombre, cantidad in pedidos:
        estado_normalizado = estado_nombre.strip().lower()
        estado_api = estado_normalizado
        pedidos_json.append(
            {
                "id": pedido.id,
                "fecha_pedido": pedido.fecha_pedido.isoformat(),
                "programacion_id": pedido.programacion_id,
                "sector_id": pedido.sector_id,
                "usuario_id": pedido.usuario_id,
                "tipo_comida": {"id": comida_id, "nombre": comida_nombre},
                "estado": {"id": estado_id, "nombre": estado_api},
                "total_solicitudes": cantidad,
            }
        )

    total_paginas = max(1, (total + por_pagina - 1) // por_pagina)
    return {
        "pedidos": pedidos_json,
        "totales": {
            "pedidos": total,
            "solicitudes": total_solicitudes,
            "por_comida": [
                {"id": comida_id, "nombre": nombre, "solicitudes": cantidad}
                for comida_id, nombre, cantidad in por_comida
            ],
            "por_tipo_menu": [
                {"id": menu_id, "nombre": nombre, "solicitudes": cantidad}
                for menu_id, nombre, cantidad in por_menu
            ],
        },
        "paginacion": {
            "total": total,
            "pagina": pagina,
            "por_pagina": por_pagina,
            "total_paginas": total_paginas,
        },
    }, 200


def obtener_detalle_pedido(request_id, usuario):
    """Obtiene el detalle si el pedido pertenece al sector del Jefe."""
    filas = queries.obtener_pedido_detalle(request_id)
    if not filas:
        return {"error": "El pedido no existe."}, 404

    pedido = filas[0][0]
    sector = queries.obtener_sector_activo_de_jefe(usuario.id)
    if sector is None or pedido.sector_id != sector.id:
        return {"error": "El pedido no pertenece a tu sector."}, 403

    solicitudes = {}
    for (
        _,
        _,
        _,
        _,
        _,
        solicitud,
        personal,
        tipo_menu,
        autorizacion,
    ) in filas:
        if solicitud is None:
            continue
        detalle = solicitudes.setdefault(
            solicitud.id,
            {
                "solicitud_id": solicitud.id,
                "persona": {
                    "id": personal.id,
                    "dni": personal.dni,
                    "nombre": personal.nombre,
                    "apellido": personal.apellido,
                },
                "tipo_menu": {
                    "id": tipo_menu.id,
                    "nombre": tipo_menu.nombre,
                },
                "autorizacion": None,
            },
        )
        autorizacion_actual = detalle["autorizacion"]
        if autorizacion is not None and (
            autorizacion_actual is None
            or autorizacion.id > autorizacion_actual["id"]
        ):
            detalle["autorizacion"] = {
                "id": autorizacion.id,
                "autorizada": autorizacion.autorizada,
                "estado": "autorizada" if autorizacion.autorizada else "rechazada",
                "fecha": (
                    autorizacion.fecha_autorizacion.isoformat()
                    if autorizacion.fecha_autorizacion
                    else None
                ),
            }

    personas = list(solicitudes.values())
    cantidades_pedidas_por_menu = {}
    cantidades_autorizadas_por_menu = {}
    revisado = False
    for detalle in personas:
        menu = detalle["tipo_menu"]
        cantidades_pedidas_por_menu.setdefault(
            menu["id"],
            {"id": menu["id"], "nombre": menu["nombre"], "cantidad": 0},
        )["cantidad"] += 1
        autorizacion = detalle["autorizacion"]
        if autorizacion is not None:
            revisado = True
            if autorizacion["autorizada"]:
                cantidades_autorizadas_por_menu.setdefault(
                    menu["id"],
                    {
                        "id": menu["id"],
                        "nombre": menu["nombre"],
                        "cantidad": 0,
                    },
                )["cantidad"] += 1

    total_autorizado = sum(
        1
        for detalle in personas
        if detalle["autorizacion"]
        and detalle["autorizacion"]["autorizada"]
    )
    estado_normalizado = filas[0][2].nombre.strip().lower()
    estado = estado_normalizado
    cantidad_pedida = len(personas)
    tipo_comida = filas[0][1]

    resultado = {
        "id": pedido.id,
        "fecha_pedido": pedido.fecha_pedido.isoformat(),
        "programacion_id": pedido.programacion_id,
        "sector": {"id": filas[0][3].id, "nombre": filas[0][3].nombre},
        "usuario_id": pedido.usuario_id,
        "tipo_comida": {"id": tipo_comida.id, "nombre": tipo_comida.nombre},
        "estado": {"id": filas[0][2].id, "nombre": estado},
        "cantidades_pedidas": {
            "total": cantidad_pedida,
            "por_comida": [
                {
                    "id": tipo_comida.id,
                    "nombre": tipo_comida.nombre,
                    "cantidad": cantidad_pedida,
                }
            ],
            "por_tipo_menu": sorted(
                cantidades_pedidas_por_menu.values(), key=lambda item: item["nombre"]
            ),
        },
        "personas": personas,
        "cantidades_autorizadas": (
            {
                "total": total_autorizado,
                "por_comida": [
                    {
                        "id": tipo_comida.id,
                        "nombre": tipo_comida.nombre,
                        "cantidad": total_autorizado,
                    }
                ],
                "por_tipo_menu": [
                    {
                        "id": menu_id,
                        "nombre": cantidades_pedidas_por_menu[menu_id]["nombre"],
                        "cantidad": cantidades_autorizadas_por_menu.get(
                            menu_id, {"cantidad": 0}
                        )["cantidad"],
                    }
                    for menu_id in sorted(
                        cantidades_pedidas_por_menu,
                        key=lambda item: cantidades_pedidas_por_menu[item]["nombre"],
                    )
                ],
            }
            if revisado
            else None
        ),
    }
    return resultado, 200


def generar_fechas(periodicidad: str, fecha_inicio: date, fecha_fin: date):
    """Expande el rango inclusivo según la periodicidad recibida."""
    fechas = []
    desplazamiento = {
        "diaria": timedelta(days=1),
        "semanal": timedelta(days=7),
    }

    if periodicidad == "mensual":
        indice_mes = 0
        while True:
            mes_total = fecha_inicio.month - 1 + indice_mes
            anio = fecha_inicio.year + mes_total // 12
            if anio > 9999:
                break
            mes = mes_total % 12 + 1
            dia = min(fecha_inicio.day, monthrange(anio, mes)[1])
            fecha = date(anio, mes, dia)
            if fecha > fecha_fin:
                break
            fechas.append(fecha)
            if len(fechas) > MAX_FECHAS_PROGRAMACION:
                raise ValueError("El rango supera el máximo de fechas permitido.")
            indice_mes += 1
        return fechas

    paso = desplazamiento.get(periodicidad)
    if paso is None:
        raise ValueError("La periodicidad no es válida.")

    fecha = fecha_inicio
    while fecha <= fecha_fin:
        fechas.append(fecha)
        if len(fechas) > MAX_FECHAS_PROGRAMACION:
            raise ValueError("El rango supera el máximo de fechas permitido.")
        try:
            fecha += paso
        except OverflowError:
            break
    return fechas


def _respuesta_error(mensaje, estado, errores=None):
    """Revierte la unidad de trabajo y arma una respuesta de dominio."""
    db.session.rollback()
    respuesta = {"error": mensaje}
    if errores:
        respuesta["errores"] = errores
    return respuesta, estado


def _fecha_de_registro(fecha_pedido):
    """Normaliza el valor DateTime del modelo a una fecha calendario."""
    if isinstance(fecha_pedido, datetime):
        return fecha_pedido.date()
    return fecha_pedido


class _ErrorPedido(Exception):
    """Error de regla de negocio con su respuesta HTTP asociada."""

    def __init__(self, mensaje, estado, errores=None):
        """Guarda el mensaje, el código HTTP y los errores por campo, si los
        hay.
        """
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.estado = estado
        self.errores = errores


def _rechazar(mensaje, estado, errores=None):
    """Interrumpe la operación con un error de negocio controlado."""
    raise _ErrorPedido(mensaje, estado, errores)


def _obtener_sector(usuario_id):
    """Resuelve el sector activo asociado al Jefe autenticado."""
    sector = queries.obtener_sector_activo_de_jefe(usuario_id)
    if sector is None:
        _rechazar("El Jefe de Servicio no tiene un sector activo asociado.", 403)
    return sector


def _obtener_comidas_y_cupos(sector, comidas_solicitadas):
    """Resuelve el catálogo y bloquea los cupos requeridos por el pedido."""
    catalogo = queries.obtener_comidas_por_nombre(list(comidas_solicitadas))
    comidas_faltantes = sorted(set(comidas_solicitadas) - set(catalogo))
    if comidas_faltantes:
        _rechazar(
            "Hay tipos de comida que no están configurados.",
            409,
            {
                nombre: "El tipo de comida no existe en el catálogo."
                for nombre in comidas_faltantes
            },
        )

    comidas = sorted(catalogo.values(), key=lambda comida: comida.id)
    cupos_por_comida = {}
    for cupo in queries.bloquear_cupos(
        sector.id, [comida.id for comida in comidas]
    ):
        if cupo.tipo_comida_id in cupos_por_comida:
            _rechazar(
                "Hay más de un cupo configurado para una comida del sector.",
                409,
            )
        cupos_por_comida[cupo.tipo_comida_id] = cupo

    for comida in comidas:
        cupo = cupos_por_comida.get(comida.id)
        if cupo is None or cupo.cantidad <= 0:
            _rechazar(
                "Falta un cupo válido para una de las comidas solicitadas.",
                409,
                {
                    comida.nombre: (
                        "No hay un cupo positivo configurado para el sector."
                    )
                },
            )
    return comidas, cupos_por_comida


def _obtener_personal_valido(ids_personal, sector):
    """Carga personas y verifica estado y alcance del sector autenticado."""
    personal_por_id = queries.obtener_personal_por_ids(ids_personal)
    inexistentes = sorted(ids_personal - set(personal_por_id))
    if inexistentes:
        _rechazar("Hay personas que no existen.", 404, {"person_ids": inexistentes})

    errores = {}
    for persona_id, persona in personal_por_id.items():
        if not persona.estado or persona.fecha_eliminacion is not None:
            errores[str(persona_id)] = "La persona está inactiva."
            continue
        tipo = persona.tipo_personal.nombre.strip().casefold()
        if tipo == "personal fijo" and persona.sector_id != sector.id:
            errores[str(persona_id)] = (
                "El Personal Fijo debe pertenecer al sector del Jefe autenticado."
            )
        elif tipo not in {"personal fijo", "residente"}:
            errores[str(persona_id)] = "El tipo de personal no es válido."
    if errores:
        _rechazar(
            "Hay personas que no pueden incluirse en el pedido.",
            400,
            {"personas": errores},
        )
    return personal_por_id


def _obtener_estado_confirmado():
    """Obtiene el estado inicial de los pedidos o informa su falta."""
    estado = queries.obtener_estado_confirmado()
    if estado is None:
        _rechazar("No está configurado el estado inicial de los pedidos.", 409)
    return estado


def _validar_residentes_entre_sectores(personal, comidas, fechas, sector):
    """Rechaza residentes con la misma comida y fecha en otro sector."""
    residentes = [
        persona.id for persona in personal.values()
        if persona.tipo_personal.nombre.strip().casefold() == "residente"
    ]
    conflictos = [
        {"person_id": persona_id, "fecha": fecha.date().isoformat(),
         "comida": comida, "sector": sector_nombre}
        for persona_id, fecha, comida, sector_nombre
        in queries.solicitudes_residentes_en_otros_sectores(
            residentes, [comida.id for comida in comidas], fechas, sector.id
        )
        if fecha.date() in fechas
    ]
    if conflictos:
        _rechazar(
            "Hay residentes con comidas asignadas en otro sector.", 409,
            {"conflictos": conflictos},
        )


def _obtener_regulares_y_validar_duplicados(
    sector,
    comidas,
    comidas_solicitadas,
    fechas,
    fecha_inicio,
    fecha_fin,
    pedido_excluido=None,
):
    """Cuenta solicitudes regulares existentes y rechaza las duplicadas."""
    fechas_programadas = set(fechas)
    ids_personal = {
        persona_id
        for personas in comidas_solicitadas.values()
        for persona_id in personas
    }
    regulares_por_comida = {}

    for comida in comidas:
        filas = queries.obtener_solicitudes_del_periodo(
            sector.id, comida.id, fecha_inicio, fecha_fin, pedido_excluido
        )
        existentes = set()
        regulares_por_fecha = {fecha: 0 for fecha in fechas}
        for personal_id, fecha_pedido, estado_solicitud in filas:
            fecha_registro = _fecha_de_registro(fecha_pedido)
            if fecha_registro not in fechas_programadas:
                continue
            if personal_id in ids_personal:
                existentes.add((fecha_registro, personal_id))
            if estado_solicitud is ESTADO_SOLICITUD_REGULAR:
                regulares_por_fecha[fecha_registro] += 1

        personas = comidas_solicitadas[comida.nombre.strip().lower()]
        duplicados = [
            persona_id
            for fecha in fechas
            for persona_id in personas
            if (fecha, persona_id) in existentes
        ]
        if duplicados:
            _rechazar(
                "La programación contiene solicitudes ya registradas.",
                409,
                {
                    "person_ids": sorted(set(duplicados)),
                    "comida": comida.nombre,
                },
            )
        regulares_por_comida[comida.id] = regulares_por_fecha

    return regulares_por_comida


def _persistir_programacion(
    datos,
    fechas,
    usuario,
    sector,
    comidas,
    cupos_por_comida,
    personal_por_id,
    estado_confirmado,
    regulares_existentes,
):
    """Persiste la programación y sus pedidos/solicitudes, sin hacer commit."""
    programacion = ProgramacionPedido(
        periodicidad=datos["periodicidad"],
        fecha_inicio=datos["fecha_inicio"],
        fecha_fin=datos["fecha_fin"],
        sector_id=sector.id,
        usuario_id=usuario.id,
    )
    db.session.add(programacion)
    db.session.flush()

    pedidos_creados = []
    for fecha in fechas:
        for comida in comidas:
            personas = datos["personas"]

            pedido = Pedido(
                fecha_pedido=datetime.combine(fecha, time.min),
                programacion_id=programacion.id,
                sector_id=sector.id,
                usuario_id=usuario.id,
                tipo_comida_id=comida.id,
                estado_id=estado_confirmado.id,
            )
            db.session.add(pedido)
            db.session.flush()

            solicitudes_json = []
            regulares = regulares_existentes[comida.id][fecha]
            for persona_id in personas:
                persona = personal_por_id[persona_id]
                estado_solicitud = (
                    ESTADO_SOLICITUD_EXCEPCION
                    if regulares >= cupos_por_comida[comida.id].cantidad
                    else ESTADO_SOLICITUD_REGULAR
                )
                if estado_solicitud is ESTADO_SOLICITUD_REGULAR:
                    regulares += 1
                solicitud = Solicitud(
                    pedido_id=pedido.id,
                    personal_id=persona.id,
                    entrega_id=None,
                    tipo_menu_id=persona.tipo_menu_id,
                    estado=estado_solicitud,
                )
                db.session.add(solicitud)
                db.session.flush()
                solicitudes_json.append(
                    {
                        "id": solicitud.id,
                        "person_id": persona.id,
                        "clasificacion": (
                            "excepcion"
                            if estado_solicitud is ESTADO_SOLICITUD_EXCEPCION
                            else "regular"
                        ),
                    }
                )
            pedidos_creados.append(
                {
                    "id": pedido.id,
                    "fecha": fecha.isoformat(),
                    "tipo_comida": comida.nombre,
                    "estado": estado_confirmado.nombre,
                    "solicitudes": solicitudes_json,
                }
            )

    return {
        "message": "Programación de pedidos creada correctamente.",
        "programacion": {
            "id": programacion.id,
            "periodicidad": programacion.periodicidad,
            "fecha_inicio": programacion.fecha_inicio.isoformat(),
            "fecha_fin": programacion.fecha_fin.isoformat(),
            "sector_id": programacion.sector_id,
            "usuario_id": programacion.usuario_id,
        },
        "pedidos": pedidos_creados,
    }


def crear_pedido(datos_entrada, usuario):
    """Orquesta validación, reglas de negocio y persistencia del pedido."""
    datos, errores = validar_datos_pedido(datos_entrada)
    if errores:
        return {"error": "Datos inválidos.", "errores": errores}, 400

    try:
        fechas = generar_fechas(
            datos["periodicidad"], datos["fecha_inicio"], datos["fecha_fin"]
        )
    except ValueError as error:
        return _respuesta_error(str(error), 400)

    try:
        sector = _obtener_sector(usuario.id)
        comidas_solicitadas = {
            nombre: datos["personas"] for nombre in datos["comidas"]
        }
        comidas, cupos_por_comida = _obtener_comidas_y_cupos(
            sector, comidas_solicitadas
        )
        ids_personal = {
            persona_id
            for personas in comidas_solicitadas.values()
            for persona_id in personas
        }
        personal_por_id = _obtener_personal_valido(ids_personal, sector)
        _validar_residentes_entre_sectores(personal_por_id, comidas, fechas, sector)
        estado_confirmado = _obtener_estado_confirmado()
        regulares_existentes = _obtener_regulares_y_validar_duplicados(
            sector,
            comidas,
            comidas_solicitadas,
            fechas,
            datos["fecha_inicio"],
            datos["fecha_fin"],
        )
        respuesta = _persistir_programacion(
            datos,
            fechas,
            usuario,
            sector,
            comidas,
            cupos_por_comida,
            personal_por_id,
            estado_confirmado,
            regulares_existentes,
        )
        db.session.commit()
        return respuesta, 201
    except _ErrorPedido as error:
        return _respuesta_error(error.mensaje, error.estado, error.errores)
    except IntegrityError:
        db.session.rollback()
        return {
            "error": "Conflicto al guardar el pedido; verificá si ya fue registrado."
        }, 409
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al crear una programación de pedidos")
        return {"error": "Ocurrió un error interno al crear el pedido."}, 500


def modificar_pedido(request_id, datos_entrada, usuario):
    """Reemplaza las personas de un pedido confirmado en una transacción."""
    if request_id > ID_MAX:
        return {"error": "El pedido no existe."}, 404
    try:
        pedido = queries.obtener_pedido_por_id(request_id, bloquear=True)
        if pedido is None:
            _rechazar("El pedido no existe.", 404)
        sector = _obtener_sector(usuario.id)
        if pedido.sector_id != sector.id:
            _rechazar("El pedido no pertenece a tu sector.", 403)
        if pedido.estado_id != _obtener_estado_confirmado().id:
            _rechazar("Solo se pueden modificar pedidos confirmados.", 409)

        personas, errores = validar_reemplazo_pedido(datos_entrada)
        if errores:
            return _respuesta_error("Datos inválidos.", 400, errores)
        if queries.pedido_tiene_historial(pedido.id):
            _rechazar(
                "No se puede modificar un pedido con autorizaciones "
                "o entregas.",
                409,
            )

        nombre_comida = pedido.tipo_comida.nombre.strip().lower()
        comidas_solicitadas = {nombre_comida: personas}
        comidas, cupos = _obtener_comidas_y_cupos(sector, comidas_solicitadas)
        personal = _obtener_personal_valido(set(personas), sector)
        fecha = _fecha_de_registro(pedido.fecha_pedido)
        _validar_residentes_entre_sectores(personal, comidas, [fecha], sector)
        regulares = _obtener_regulares_y_validar_duplicados(
            sector, comidas, comidas_solicitadas, [fecha], fecha, fecha,
            pedido_excluido=pedido.id,
        )
        _reemplazar_solicitudes(
            pedido, personas, personal, cupos[pedido.tipo_comida_id].cantidad,
            regulares[pedido.tipo_comida_id][fecha],
        )
        pedido.fecha_modificacion = func.now()
        db.session.flush()
        resultado, status = obtener_detalle_pedido(pedido.id, usuario)
        if status != 200:
            _rechazar(resultado["error"], status)
        db.session.commit()
        return resultado, 200
    except _ErrorPedido as error:
        return _respuesta_error(error.mensaje, error.estado, error.errores)
    except IntegrityError:
        db.session.rollback()
        _LOGGER.exception("Conflicto al modificar el pedido %s", request_id)
        return {"error": "Conflicto al guardar el pedido."}, 409
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al modificar el pedido %s", request_id)
        return {
            "error": "Ocurrió un error interno al modificar el pedido."
        }, 500


def _reemplazar_solicitudes(pedido, personas, personal, cupo, regulares):
    """Conserva IDs y menús; retira y agrega personas según el reemplazo."""
    existentes = {
        solicitud.personal_id: solicitud
        for solicitud in queries.obtener_solicitudes_por_pedido(pedido.id)
    }
    for persona_id, solicitud in existentes.items():
        if persona_id not in personal:
            solicitud.delete()
    for persona_id in personas:
        solicitud = existentes.get(persona_id)
        if solicitud is None:
            solicitud = Solicitud(
                pedido_id=pedido.id, personal_id=persona_id,
                tipo_menu_id=personal[persona_id].tipo_menu_id,
            )
            db.session.add(solicitud)
        solicitud.estado = (
            ESTADO_SOLICITUD_EXCEPCION if regulares >= cupo
            else ESTADO_SOLICITUD_REGULAR
        )
        if solicitud.estado is ESTADO_SOLICITUD_REGULAR:
            regulares += 1
