"""Generación transaccional de almuerzos para residentes."""

import logging
from datetime import datetime, time, timedelta

from sqlalchemy.exc import IntegrityError

from core.database import db
from core.models import Autorizacion, Pedido, Solicitud
from core.resident_lunches import queries
from core.resident_lunches.validators import validar_generacion

_LOGGER = logging.getLogger(__name__)


def generar(datos_entrada, usuario):
    """Genera almuerzos nominados y devuelve los omitidos por fecha."""
    datos, errores = validar_generacion(datos_entrada)
    if errores:
        return {"error": "Datos inválidos.", "errores": errores}, 400
    inicio, fin = datos["fecha_inicio"], datos["fecha_fin"]
    if (fin - inicio).days >= 366:
        return {"error": "El período no puede superar 366 días."}, 400
    try:
        sector = queries.sector_residentes()
        if sector is None or not sector.activo:
            db.session.rollback()
            return {"error": "No existe un sector Residentes activo."}, 400
        comida, estado = queries.catalogos()
        if comida is None or estado is None:
            db.session.rollback()
            return {"error": "Faltan el tipo Almuerzo o el estado Autorizado."}, 409
        personas = queries.residentes_activos()
        ids = {p.id for p in personas}
        if not set(datos["excluidos"]).issubset(ids):
            db.session.rollback()
            return {"error": "Las exclusiones deben ser residentes activos.", "errores": {"excluidos": "Revisá la lista de residentes."}}, 400
        pedidos = queries.pedidos_sector(sector.id, inicio, fin)
        por_fecha = {}
        for pedido in pedidos:
            fecha = pedido.fecha_pedido.date()
            if fecha in por_fecha or pedido.tipo_comida_id != comida.id or pedido.estado_id != estado.id:
                db.session.rollback()
                return {"error": "El pedido existente de Residentes no admite la generación.", "errores": {"fecha": fecha.isoformat()}}, 409
            por_fecha[fecha] = pedido
        existentes = {
            (persona_id, fecha.date()): sector_nombre
            for persona_id, fecha, sector_nombre in queries.solicitudes_existentes(ids, comida.id, inicio, fin)
        }
        excluidos = set(datos["excluidos"])
        omitidos = []
        generados = 0
        fecha = inicio
        while True:
            for persona in personas:
                motivo = "Excluido por el usuario." if persona.id in excluidos else None
                if motivo is None and (persona.id, fecha) in existentes:
                    motivo = f"Ya tiene almuerzo asignado en {existentes[(persona.id, fecha)]}."
                if motivo:
                    omitidos.append({"person_id": persona.id, "nombre": persona.nombre, "apellido": persona.apellido, "fecha": fecha.isoformat(), "motivo": motivo})
                    continue
                pedido = por_fecha.get(fecha)
                if pedido is None:
                    pedido = Pedido(fecha_pedido=datetime.combine(fecha, time.min), sector_id=sector.id, usuario_id=usuario.id, tipo_comida_id=comida.id, estado_id=estado.id)
                    db.session.add(pedido)
                    db.session.flush()
                    por_fecha[fecha] = pedido
                solicitud = Solicitud(pedido_id=pedido.id, personal_id=persona.id, tipo_menu_id=persona.tipo_menu_id, estado=None)
                db.session.add(solicitud)
                db.session.flush()
                db.session.add(Autorizacion(solicitud_id=solicitud.id, autorizada=True, user_id=usuario.id, fecha_autorizacion=datetime.now()))
                generados += 1
            if fecha == fin:
                break
            fecha += timedelta(days=1)
        db.session.commit()
        return {"generados": generados, "omitidos": omitidos}, 201
    except IntegrityError:
        db.session.rollback()
        _LOGGER.exception("Conflicto al generar almuerzos de residentes")
        return {"error": "Conflicto al generar almuerzos; revisá los datos."}, 409
    except Exception:
        db.session.rollback()
        _LOGGER.exception("Error al generar almuerzos de residentes")
        return {"error": "No se pudieron generar los almuerzos."}, 500
