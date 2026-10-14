"""Servicios de negocio para cupos."""

from datetime import date

from sqlalchemy.exc import IntegrityError

from core.constants import ROL_JEFE_SERVICIO
from core.configuracion.services import obtener_elementos_por_pagina
from core.database import db
from core.models import Cupo
from core.cupos import queries
from core.cupos.validators import validar_cupo
from core.sectores.services import obtener_sector_utilizable


def crear_cupo(datos):
    """Crea un cupo para un sector activo y un tipo de comida existente."""
    datos, errores = validar_cupo(datos)
    if errores:
        return None, errores, 400

    sector, error_sector = obtener_sector_utilizable(datos["sector_id"])
    if error_sector:
        return None, {"sector": error_sector}, 400

    comida = queries.obtener_tipo_comida(datos["tipo_comida_id"])
    if comida is None:
        return None, {"comida": "El tipo de comida no existe."}, 400

    if queries.obtener_cupo(datos["sector_id"], datos["tipo_comida_id"]):
        return None, {"general": "Ya existe un cupo para ese sector y comida."}, 409

    cupo = Cupo(
        sector_id=sector.id,
        tipo_comida_id=comida.id,
        cantidad=datos["cantidad"],
    )
    db.session.add(cupo)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, {"general": "Ya existe un cupo para ese sector y comida."}, 409

    return cupo, {}, 201


def modificar_cupo(cupo_id, datos):
    """Modifica un cupo sin recalcular solicitudes ya registradas."""
    datos, errores = validar_cupo(datos)
    if errores:
        return None, errores, 400

    cupo = queries.obtener_cupo_por_id(cupo_id)
    if cupo is None:
        return None, {"general": "El cupo no existe."}, 404

    if datos["sector_id"] == cupo.sector_id:
        sector = queries.obtener_sector(datos["sector_id"])
        if sector is None or sector.fecha_eliminacion is not None:
            return None, {"sector": "El sector no existe."}, 400
    else:
        sector, error_sector = obtener_sector_utilizable(datos["sector_id"])
        if error_sector:
            return None, {"sector": error_sector}, 400

    comida = queries.obtener_tipo_comida(datos["tipo_comida_id"])
    if comida is None:
        return None, {"comida": "El tipo de comida no existe."}, 400

    existente = queries.obtener_cupo(datos["sector_id"], datos["tipo_comida_id"])
    if existente is not None and existente.id != cupo.id:
        return None, {"general": "Ya existe un cupo para ese sector y comida."}, 409

    comprometidas = queries.max_cantidad_autorizada_o_entregada(
        datos["sector_id"], datos["tipo_comida_id"], date.today()
    )
    if datos["cantidad"] < comprometidas:
        return None, {
            "cantidad": (
                "La cantidad no puede ser menor que las comidas ya autorizadas "
                "o entregadas para ese sector y comida."
            )
        }, 400

    cupo.sector_id = sector.id
    cupo.tipo_comida_id = comida.id
    cupo.cantidad = datos["cantidad"]
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, {"general": "Ya existe un cupo para ese sector y comida."}, 409

    return cupo, {}, 200


def serializar_cupo(cupo):
    """Convierte un cupo persistido a la representación JSON de la API."""
    return {
        "id": cupo.id,
        "sector": {"id": cupo.Sector.id, "nombre": cupo.Sector.nombre, "activo": cupo.Sector.activo},
        "comida": {
            "id": cupo.tipo_comida.id,
            "nombre": cupo.tipo_comida.nombre,
        },
        "cantidad": cupo.cantidad,
    }


def obtener_cupo_visible(quota_id, usuario):
    """Obtiene un cupo respetando el alcance del rol autenticado."""
    cupo = queries.obtener_cupo_por_id(quota_id)
    if cupo is None:
        return None, "El cupo no existe.", 404

    if usuario.rol.nombre == ROL_JEFE_SERVICIO:
        sector_id = queries.obtener_sector_activo_de_jefe(usuario.id)
        if sector_id is None or cupo.sector_id != sector_id:
            return None, "El cupo no pertenece a tu sector.", 403

    return cupo, None, 200


def obtener_listado_cupos(filtros, usuario):
    """Lista cupos aplicando el alcance del rol autenticado."""
    filtros = filtros.copy()
    if usuario.rol.nombre == ROL_JEFE_SERVICIO:
        sector_id = queries.obtener_sector_activo_de_jefe(usuario.id)
        solicitado = filtros.get("sector_id")
        if sector_id is None or (solicitado is not None and solicitado != sector_id):
            return None, "Solo se pueden consultar los cupos de tu propio sector.", 403
        filtros["sector_id"] = sector_id

    por_pagina = obtener_elementos_por_pagina()
    pagina = filtros["pagina"]
    cupos, total = queries.listar_cupos(filtros, pagina, por_pagina)
    total_paginas = max(1, -(-total // por_pagina))
    if pagina > total_paginas:
        pagina = total_paginas
        cupos, total = queries.listar_cupos(filtros, pagina, por_pagina)
    return {
        "cupos": [serializar_cupo(cupo) for cupo in cupos],
        "total": total,
        "pagina": pagina,
        "total_paginas": total_paginas,
        "por_pagina": por_pagina,
    }, None, 200
