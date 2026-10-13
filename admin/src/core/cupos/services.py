"""Servicios de negocio para cupos."""

from sqlalchemy.exc import IntegrityError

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


def serializar_cupo(cupo):
    """Convierte un cupo persistido a la representación JSON de la API."""
    return {
        "id": cupo.id,
        "sector": {"id": cupo.Sector.id, "nombre": cupo.Sector.nombre},
        "comida": {
            "id": cupo.tipo_comida.id,
            "nombre": cupo.tipo_comida.nombre,
        },
        "cantidad": cupo.cantidad,
    }
