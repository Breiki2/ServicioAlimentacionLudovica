"""Reglas de negocio para pedidos agrupados por sector y fecha."""

import logging
from calendar import monthrange
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from core.authorizations.services import _iso, _misma_version
from core.authorizations.validators import validar_version_pedido
from core.configuracion.services import obtener_configuracion, obtener_elementos_por_pagina
from core.constants import TIPO_PERSONAL_RESIDENTE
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
ZONA_HOSPITAL = ZoneInfo("America/Argentina/Buenos_Aires")


def _respuesta_error(mensaje, estado, errores=None):
    respuesta = {"error": mensaje}
    if errores:
        respuesta["errores"] = errores
    return respuesta, estado


class _ErrorPedido(Exception):
    """Error de negocio con respuesta HTTP."""

    def __init__(self, mensaje, estado, errores=None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.estado = estado
        self.errores = errores


def _rechazar(mensaje, estado, errores=None):
    raise _ErrorPedido(mensaje, estado, errores)


def _fecha_actual():
    return datetime.now(ZONA_HOSPITAL).date()


def _validar_fechas_disponibles(fechas):
    """Valida fechas pasadas y el corte configurado por el Administrador."""
    configuracion = obtener_configuracion()
    ahora = datetime.now(ZONA_HOSPITAL)
    errores = []
    for fecha in fechas:
        if fecha < ahora.date():
            errores.append({"fecha": fecha.isoformat(), "motivo": "pasada"})
            continue
        limite = datetime.combine(
            fecha - timedelta(days=1), configuracion.hora_corte_pedidos,
            tzinfo=ZONA_HOSPITAL,
        )
        if ahora > limite:
            errores.append({"fecha": fecha.isoformat(), "motivo": "corte_vencido"})
    return errores


def _es_modificable(pedido):
    """Indica si el pedido puede editarse o eliminarse (CRI-24 E2)."""
    return (
        pedido.Estado.nombre.strip().casefold() == "confirmado"
        and not _validar_fechas_disponibles([pedido.fecha_pedido])
        and not queries.pedido_tiene_historial(pedido.id)
    )


def _obtener_sector(usuario_id):
    sector = queries.obtener_sector_activo_de_jefe(usuario_id)
    if sector is None:
        _rechazar("El Jefe de Servicio no tiene un sector activo.", 403)
    return sector


def _obtener_comidas_y_cupos(sector, comidas_solicitadas):
    comidas = queries.obtener_comidas_por_nombre(comidas_solicitadas)
    faltantes = sorted(set(comidas_solicitadas) - set(comidas))
    if faltantes:
        _rechazar(
            "Hay tipos de comida inexistentes.",
            400,
            {"comidas": faltantes},
        )
    cupos = queries.bloquear_cupos(sector.id, [comida.id for comida in comidas.values()])
    por_id = {cupo.tipo_comida_id: cupo for cupo in cupos}
    faltantes = [comida.nombre for comida in comidas.values() if comida.id not in por_id]
    if faltantes:
        _rechazar(
            "No hay cupo configurado para todas las comidas seleccionadas.",
            409,
            {"comidas": sorted(faltantes)},
        )
    return comidas, por_id


def _obtener_personal_valido(ids_personal, sector):
    personal = queries.obtener_personal_por_ids(ids_personal)
    if len(personal) != len(ids_personal):
        _rechazar("Una o mas personas no existen.", 400)
    for persona in personal.values():
        if not persona.estado or persona.fecha_eliminacion is not None:
            _rechazar(
                "No se pueden incluir personas inactivas.",
                400,
                {"person_id": persona.id},
            )
        tipo = persona.tipo_personal.nombre.strip().casefold()
        if tipo != TIPO_PERSONAL_RESIDENTE.casefold() and persona.sector_id != sector.id:
            _rechazar(
                "El personal fijo debe pertenecer al sector del Jefe.",
                403,
                {"person_id": persona.id},
            )
    return personal


def _validar_residentes_entre_sectores(personal, comidas, fechas, sector):
    residentes = [
        persona_id
        for persona_id, persona in personal.items()
        if persona.tipo_personal.nombre.strip().casefold() == TIPO_PERSONAL_RESIDENTE.casefold()
    ]
    if not residentes:
        return
    conflictos = [
        {
            "person_id": persona_id,
            "fecha": fecha.isoformat(),
            "comida": comida,
            "sector": sector_nombre,
        }
        for persona_id, fecha, comida, sector_nombre in queries.solicitudes_residentes_en_otros_sectores(
            residentes, [item.id for item in comidas.values()], fechas, sector.id
        )
        if fecha in fechas
    ]
    if conflictos:
        _rechazar(
            "Hay residentes con comidas asignadas en otro sector.",
            409,
            {"conflictos": conflictos},
        )


def _obtener_regulares_y_validar_duplicados(
    sector, comidas, comidas_solicitadas, fechas, fecha_inicio, fecha_fin,
    pedido_excluido=None,
):
    """Cuenta regulares previos y detecta solicitudes repetidas."""
    regulares_por_comida = {}
    for comida in comidas.values():
        filas = queries.obtener_solicitudes_del_periodo(
            sector.id, comida.id, fecha_inicio, fecha_fin, pedido_excluido
        )
        regulares_por_fecha = {fecha: 0 for fecha in fechas}
        seleccionadas = set(comidas_solicitadas[comida.nombre.strip().lower()])
        repetidos = []
        for personal_id, fecha_pedido, estado in filas:
            if fecha_pedido not in regulares_por_fecha:
                continue
            if personal_id in seleccionadas:
                repetidos.append({"person_id": personal_id, "fecha": fecha_pedido.isoformat(), "comida": comida.nombre})
            if estado is ESTADO_SOLICITUD_REGULAR:
                regulares_por_fecha[fecha_pedido] += 1
        if repetidos:
            _rechazar(
                "La programacion contiene solicitudes ya registradas.",
                409,
                {"conflictos": repetidos},
            )
        regulares_por_comida[comida.id] = regulares_por_fecha
    return regulares_por_comida


def _personas_por_comida(personas):
    resultado = {}
    for persona in personas:
        for comida in persona["comidas"]:
            resultado.setdefault(comida, []).append(persona["person_id"])
    return resultado


def _persistir_programacion(
    datos, fechas, usuario, sector, comidas, cupos_por_comida,
    personal_por_id, estado_confirmado, regulares_existentes,
):
    """Persiste una programación y un pedido por fecha sin hacer commit."""
    programacion = ProgramacionPedido(
        periodicidad=datos["periodicidad"],
        fecha_inicio=datos["fecha_inicio"],
        fecha_fin=datos["fecha_fin"],
        sector_id=sector.id,
        usuario_id=usuario.id,
    )
    db.session.add(programacion)
    db.session.flush()
    comidas_por_persona = _personas_por_comida(datos["personas"])
    pedidos_json = []

    for fecha in fechas:
        pedido = Pedido(
            fecha_pedido=fecha,
            programacion_id=programacion.id,
            sector_id=sector.id,
            usuario_id=usuario.id,
            estado_id=estado_confirmado.id,
        )
        db.session.add(pedido)
        db.session.flush()
        solicitudes_json = []
        for nombre, persona_ids in comidas_por_persona.items():
            comida = comidas[nombre]
            regulares = regulares_existentes[comida.id][fecha]
            for persona_id in persona_ids:
                persona = personal_por_id[persona_id]
                estado = (
                    ESTADO_SOLICITUD_EXCEPCION
                    if regulares >= cupos_por_comida[comida.id].cantidad
                    else ESTADO_SOLICITUD_REGULAR
                )
                if estado is ESTADO_SOLICITUD_REGULAR:
                    regulares += 1
                solicitud = Solicitud(
                    pedido_id=pedido.id,
                    personal_id=persona_id,
                    tipo_comida_id=comida.id,
                    tipo_menu_id=persona.tipo_menu_id,
                    estado=estado,
                )
                db.session.add(solicitud)
                db.session.flush()
                solicitudes_json.append({
                    "id": solicitud.id,
                    "person_id": persona_id,
                    "tipo_comida": {"id": comida.id, "nombre": comida.nombre},
                    "clasificacion": "excepcion" if estado else "regular",
                })
        pedidos_json.append({
            "id": pedido.id,
            "fecha": fecha.isoformat(),
            "estado": estado_confirmado.nombre,
            "solicitudes": solicitudes_json,
        })
    return {
        "message": "Programacion de pedidos creada correctamente.",
        "programacion": {
            "id": programacion.id,
            "periodicidad": programacion.periodicidad,
            "fecha_inicio": programacion.fecha_inicio.isoformat(),
            "fecha_fin": programacion.fecha_fin.isoformat(),
            "sector_id": programacion.sector_id,
            "usuario_id": programacion.usuario_id,
            "fechas": [fecha.isoformat() for fecha in fechas],
        },
        "pedidos": pedidos_json,
    }


def crear_pedido(datos_entrada, usuario):
    """Crea una programacion completa de forma atomica."""
    datos, errores = validar_datos_pedido(datos_entrada)
    if errores:
        return {"error": "Datos invalidos.", "errores": errores}, 400
    try:
        try:
            fechas_generadas = generar_fechas(
                datos["periodicidad"], datos["fecha_inicio"], datos["fecha_fin"]
            )
        except ValueError as error:
            return _respuesta_error(str(error), 400)
        fechas = [fecha for fecha in fechas_generadas if fecha not in datos["excluidos"]]
        fuera_del_rango = [
            fecha.isoformat()
            for fecha in datos["excluidos"]
            if fecha < datos["fecha_inicio"] or fecha > datos["fecha_fin"]
        ]
        if fuera_del_rango:
            return _respuesta_error(
                "Hay exclusiones fuera del rango solicitado.",
                400,
                {"excluidos": fuera_del_rango},
            )
        if not fechas:
            return _respuesta_error("No quedan fechas despues de las exclusiones.", 400)
        errores_fechas = _validar_fechas_disponibles(fechas)
        if errores_fechas:
            return _respuesta_error("Hay fechas no disponibles.", 400, {"fechas": errores_fechas})

        sector = _obtener_sector(usuario.id)
        existentes = [
            fecha.isoformat()
            for fecha in fechas
            if queries.obtener_pedido_sector_fecha(sector.id, fecha) is not None
        ]
        if existentes:
            return _respuesta_error(
                "Ya existen pedidos para algunas fechas.", 409, {"fechas": existentes}
            )
        comidas_solicitadas = _personas_por_comida(datos["personas"])
        comidas, cupos = _obtener_comidas_y_cupos(sector, comidas_solicitadas)
        personal = _obtener_personal_valido(
            {persona["person_id"] for persona in datos["personas"]}, sector
        )
        _validar_residentes_entre_sectores(personal, comidas, fechas, sector)
        regulares = _obtener_regulares_y_validar_duplicados(
            sector, comidas, comidas_solicitadas, fechas,
            datos["fecha_inicio"], datos["fecha_fin"],
        )
        estado = queries.obtener_estado_confirmado()
        if estado is None:
            return {"error": "No esta configurado el estado Confirmado."}, 500
        respuesta = _persistir_programacion(
            datos, fechas, usuario, sector, comidas, cupos, personal, estado, regulares
        )
        db.session.commit()
        return respuesta, 201
    except _ErrorPedido as error:
        db.session.rollback()
        return _respuesta_error(error.mensaje, error.estado, error.errores)
    except IntegrityError:
        db.session.rollback()
        _LOGGER.exception("Conflicto al crear pedidos")
        return {"error": "Conflicto al guardar los pedidos."}, 409
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al crear una programacion de pedidos")
        return {"error": "Ocurrio un error interno al crear el pedido."}, 500


def obtener_pedidos(usuario, filtros, pagina=1):
    """Lista pedidos del sector del Jefe autenticado."""
    sector = queries.obtener_sector_activo_de_jefe(usuario.id)
    if sector is None:
        return {"error": "El Jefe de Servicio no tiene un sector activo asociado."}, 403
    por_pagina = obtener_elementos_por_pagina()
    filas, total, total_solicitudes, por_comida, por_menu = queries.listar_pedidos_por_sector(
        sector.id, filtros, pagina, por_pagina
    )
    pedidos = []
    for pedido, estado, cantidad in filas:
        solicitudes = queries.obtener_solicitudes_por_pedido(pedido.id)
        comidas = {}
        for solicitud in solicitudes:
            item = comidas.setdefault(
                solicitud.tipo_comida_id,
                {"id": solicitud.tipo_comida_id, "nombre": solicitud.tipo_comida.nombre, "solicitudes": 0, "regulares": 0, "excepciones": 0},
            )
            item["solicitudes"] += 1
            item["excepciones" if solicitud.estado else "regulares"] += 1
        pedidos.append({
            "id": pedido.id,
            "fecha_pedido": pedido.fecha_pedido.isoformat(),
            "programacion_id": pedido.programacion_id,
            "sector_id": pedido.sector_id,
            "usuario_id": pedido.usuario_id,
            "estado": {"id": estado.id, "nombre": estado.nombre.strip().lower()},
            "total_solicitudes": cantidad,
            "comidas": list(comidas.values()),
        })
    total_paginas = max(1, (total + por_pagina - 1) // por_pagina)
    return {
        "pedidos": pedidos,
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
    """Obtiene el detalle de un pedido del sector del Jefe."""
    filas = queries.obtener_pedido_detalle(request_id)
    if not filas:
        return {"error": "El pedido no existe."}, 404
    pedido, estado, sector, creador = filas[0][:4]
    propio = queries.obtener_sector_activo_de_jefe(usuario.id)
    if propio is None or pedido.sector_id != propio.id:
        return {"error": "El pedido no pertenece a tu sector."}, 403

    personas = _personas_desde_filas(filas)
    pedidas, autorizadas, por_comida, por_menu = _totales(personas)
    programacion_datos = None
    if pedido.programacion_id:
        prog = db.session.get(ProgramacionPedido, pedido.programacion_id)
        if prog:
            pedidos_prog = db.session.execute(
                select(Pedido.id, Pedido.fecha_pedido)
                .where(Pedido.programacion_id == prog.id, Pedido.fecha_eliminacion.is_(None))
                .order_by(Pedido.fecha_pedido)
            ).all()
            fechas_efectivas = [fecha.isoformat() for _, fecha in pedidos_prog]
            todas_fechas = [f.isoformat() for f in generar_fechas(prog.periodicidad, prog.fecha_inicio, prog.fecha_fin)]
            excluidas = [f for f in todas_fechas if f not in fechas_efectivas]
            programacion_datos = {
                "id": prog.id,
                "periodicidad": prog.periodicidad,
                "fecha_inicio": prog.fecha_inicio.isoformat(),
                "fecha_fin": prog.fecha_fin.isoformat(),
                "total_dias": len(fechas_efectivas),
                "fechas": fechas_efectivas,
                "dias": [
                    {"id": dia_id, "fecha": fecha.isoformat()}
                    for dia_id, fecha in pedidos_prog
                ],
                "excluidos": excluidas,
            }
            if len(pedidos_prog) > 1:
                # Totales de la serie: suma real de cada día (pueden diferir
                # tras editar un día), no el día actual multiplicado.
                de_la_serie = []
                for dia_id, _ in pedidos_prog:
                    filas_dia = filas if dia_id == pedido.id else (
                        queries.obtener_pedido_detalle(dia_id)
                    )
                    de_la_serie.extend(_personas_desde_filas(filas_dia))
                pedidas, autorizadas, por_comida, por_menu = _totales(
                    de_la_serie
                )

    return {
        "id": pedido.id,
        "fecha_pedido": pedido.fecha_pedido.isoformat(),
        "programacion_id": pedido.programacion_id,
        "programacion": programacion_datos,
        "sector": {"id": sector.id, "nombre": sector.nombre},
        "usuario_id": pedido.usuario_id,
        "estado": {"id": estado.id, "nombre": estado.nombre.strip().lower()},
        "motivo_rechazo": pedido.motivo_rechazo,
        "fecha_modificacion": _iso(pedido.fecha_modificacion),
        "modificable": _es_modificable(pedido),
        "cantidades_pedidas": {"total": pedidas, "por_comida": list(por_comida.values()), "por_tipo_menu": list(por_menu.values())},
        "cantidades_autorizadas": {"total": autorizadas} if any(item["autorizacion"] for item in personas) else None,
        "personas": personas,
    }, 200


def _personas_desde_filas(filas):
    """Arma las solicitudes nominadas de un pedido con su última decisión."""
    solicitudes = {}
    for _, _, _, _, solicitud, personal, menu, comida, autorizacion in filas:
        if solicitud is None:
            continue
        detalle = solicitudes.setdefault(solicitud.id, {
            "solicitud_id": solicitud.id,
            "persona": {"id": personal.id, "dni": personal.dni, "nombre": personal.nombre, "apellido": personal.apellido},
            "comida": {"id": comida.id, "nombre": comida.nombre},
            "tipo_menu": {"id": menu.id, "nombre": menu.nombre},
            "clasificacion": None if solicitud.estado is None else ("excepcion" if solicitud.estado else "regular"),
            "autorizacion": None,
        })
        if autorizacion is not None and (
            detalle["autorizacion"] is None or autorizacion.id > detalle["autorizacion"]["id"]
        ):
            detalle["autorizacion"] = {
                "id": autorizacion.id,
                "autorizada": autorizacion.autorizada,
                "estado": "autorizada" if autorizacion.autorizada else "rechazada",
                "fecha": autorizacion.fecha_autorizacion.isoformat() if autorizacion.fecha_autorizacion else None,
            }
    return list(solicitudes.values())


def _totales(personas):
    """Calcula pedidas, autorizadas y desgloses por comida y menú."""
    autorizadas = sum(
        1 for item in personas
        if item["autorizacion"] and item["autorizacion"]["autorizada"]
    )
    por_comida = {}
    por_menu = {}
    for item in personas:
        comida = item["comida"]
        menu = item["tipo_menu"]
        por_comida.setdefault(comida["id"], {**comida, "cantidad": 0})["cantidad"] += 1
        por_menu.setdefault(menu["id"], {**menu, "cantidad": 0})["cantidad"] += 1
    return len(personas), autorizadas, por_comida, por_menu


def generar_fechas(periodicidad: str, fecha_inicio: date, fecha_fin: date):
    """Expande un rango inclusivo según periodicidad."""
    if periodicidad == "diaria":
        paso = timedelta(days=1)
    elif periodicidad in {"semanal", "mensual"}:
        paso = timedelta(days=1)
    elif periodicidad == "mensual":
        fechas = []
        indice = 0
        while True:
            total = fecha_inicio.month - 1 + indice
            anio = fecha_inicio.year + total // 12
            mes = total % 12 + 1
            fecha = date(anio, mes, min(fecha_inicio.day, monthrange(anio, mes)[1]))
            if fecha > fecha_fin:
                return fechas
            fechas.append(fecha)
            if len(fechas) > MAX_FECHAS_PROGRAMACION:
                raise ValueError("El rango supera el máximo permitido.")
            indice += 1
    else:
        raise ValueError("La periodicidad no es válida.")
    fechas = []
    fecha = fecha_inicio
    while fecha <= fecha_fin:
        fechas.append(fecha)
        if len(fechas) > MAX_FECHAS_PROGRAMACION:
            raise ValueError("El rango supera el máximo permitido.")
        fecha += paso
    return fechas


def _reemplazar_solicitudes(pedido, personas, personal, comidas, cupos, regulares):
    existentes = {
        (solicitud.personal_id, solicitud.tipo_comida_id): solicitud
        for solicitud in queries.obtener_solicitudes_por_pedido(pedido.id)
    }
    personas_por_comida = _personas_por_comida(personas)
    seleccionadas = {
        (persona_id, comidas[nombre].id)
        for nombre, persona_ids in personas_por_comida.items()
        for persona_id in persona_ids
    }
    for clave, solicitud in existentes.items():
        if clave not in seleccionadas:
            solicitud.delete()
    contador = dict(regulares)
    for nombre, persona_ids in personas_por_comida.items():
        comida = comidas[nombre]
        cupo = cupos[comida.id]
        for persona_id in persona_ids:
            solicitud = existentes.get((persona_id, comida.id))
            estado = contador[comida.id] >= cupo.cantidad
            if solicitud is None:
                solicitud = Solicitud(
                    pedido_id=pedido.id,
                    personal_id=persona_id,
                    tipo_comida_id=comida.id,
                    tipo_menu_id=personal[persona_id].tipo_menu_id,
                )
                db.session.add(solicitud)
            solicitud.estado = estado
            if not estado:
                contador[comida.id] += 1


def modificar_pedido(request_id, datos_entrada, usuario):
    """Reemplaza las solicitudes de un pedido confirmado."""
    if request_id > ID_MAX:
        return {"error": "El pedido no existe."}, 404
    try:
        pedido = queries.obtener_pedido_por_id(request_id, bloquear=True)
        if pedido is None:
            _rechazar("El pedido no existe.", 404)
        sector = _obtener_sector(usuario.id)
        if pedido.sector_id != sector.id:
            _rechazar("El pedido no pertenece a tu sector.", 403)
        if pedido.Estado.nombre.strip().casefold() != "confirmado":
            _rechazar("Solo se pueden modificar pedidos confirmados.", 409)
        if _validar_fechas_disponibles([pedido.fecha_pedido]):
            _rechazar("El pedido ya superó el horario de corte.", 409)
        if queries.pedido_tiene_historial(pedido.id):
            _rechazar("No se puede modificar un pedido con historial.", 409)
        personas, errores = validar_reemplazo_pedido(datos_entrada)
        if (
            isinstance(datos_entrada, dict)
            and "fecha_modificacion" in datos_entrada
        ):
            version, error_version = validar_version_pedido(datos_entrada)
            errores.update(error_version)
            if version is not None and not _misma_version(
                pedido.fecha_modificacion, version
            ):
                _rechazar(
                    "El pedido cambió mientras lo editabas. "
                    "Revisá los datos actualizados.",
                    409,
                    {"fecha_modificacion": _iso(pedido.fecha_modificacion)},
                )
        if errores:
            return _respuesta_error("Datos invalidos.", 400, errores)
        comidas_solicitadas = _personas_por_comida(personas)
        if not comidas_solicitadas:
            _rechazar("Debe quedar al menos una comida seleccionada.", 400)
        comidas, cupos = _obtener_comidas_y_cupos(sector, comidas_solicitadas)
        ids = {persona["person_id"] for persona in personas}
        personal = _obtener_personal_valido(ids, sector)
        _validar_residentes_entre_sectores(personal, comidas, [pedido.fecha_pedido], sector)
        filas = _obtener_regulares_y_validar_duplicados(
            sector, comidas, comidas_solicitadas, [pedido.fecha_pedido],
            pedido.fecha_pedido, pedido.fecha_pedido, pedido.id,
        )
        regulares = {comida_id: filas[comida_id][pedido.fecha_pedido] for comida_id in filas}
        _reemplazar_solicitudes(pedido, personas, personal, comidas, cupos, regulares)
        pedido.fecha_modificacion = func.now()
        db.session.flush()
        resultado, status = obtener_detalle_pedido(pedido.id, usuario)
        if status != 200:
            _rechazar(resultado["error"], status)
        db.session.commit()
        return resultado, 200
    except _ErrorPedido as error:
        db.session.rollback()
        return _respuesta_error(error.mensaje, error.estado, error.errores)
    except IntegrityError:
        db.session.rollback()
        _LOGGER.exception("Conflicto al modificar el pedido %s", request_id)
        return {"error": "Conflicto al guardar el pedido."}, 409
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al modificar el pedido %s", request_id)
        return {"error": "Ocurrio un error interno al modificar el pedido."}, 500


def delete_pedido(request_id, usuario, alcance="serie"):
    """Elimina logicamente un pedido o toda su programacion sin historial.

    Con ``alcance="dia"`` retira solo ese pedido aunque pertenezca a una
    programación; por defecto retira la programación completa.
    """
    try:
        sector = _obtener_sector(usuario.id)
        pedido = queries.obtener_pedido_por_id(request_id, bloquear=True)
        if pedido is None:
            return {"error": "El pedido no existe."}, 404
        if pedido.sector_id != sector.id:
            return {"error": "El pedido no pertenece a tu sector."}, 403
        pedidos = [pedido]
        if pedido.programacion_id and alcance == "serie":
            pedidos = db.session.scalars(
                select(Pedido)
                .where(
                    Pedido.programacion_id == pedido.programacion_id,
                    Pedido.sector_id == sector.id,
                    Pedido.fecha_eliminacion.is_(None),
                )
                .with_for_update()
            ).all()
        if any(item.Estado.nombre.strip().casefold() != "confirmado" for item in pedidos):
            return {"error": "Solo se pueden eliminar pedidos confirmados."}, 409
        if _validar_fechas_disponibles([item.fecha_pedido for item in pedidos]):
            return {"error": "El pedido ya superó el horario de corte."}, 409
        if any(queries.pedido_tiene_historial(item.id) for item in pedidos):
            return {"error": "No se puede eliminar un pedido con historial."}, 409
        for item in pedidos:
            for solicitud in queries.obtener_solicitudes_por_pedido(item.id):
                solicitud.delete()
            item.delete()
        db.session.commit()
        return {"message": "Pedido eliminado correctamente."}, 200
    except _ErrorPedido as error:
        db.session.rollback()
        return _respuesta_error(error.mensaje, error.estado, error.errores)
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al eliminar el pedido %s", request_id)
        return {"error": "Ocurrio un error interno al eliminar el pedido."}, 500
