"""Horario de servicio aplicable a las correcciones de autorización."""

from datetime import datetime, time, timedelta

from core.configuracion.services import serializar_configuracion
from core.constants import ZONA_HOSPITAL


def comidas_en_servicio(fecha_pedido, ahora=None):
    """Devuelve las comidas del pedido cuya franja de servicio está en curso."""
    ahora = ahora or datetime.now(ZONA_HOSPITAL)
    if fecha_pedido > ahora.date() or (ahora.date() - fecha_pedido).days > 1:
        return set()

    activas = set()
    for comida, rango in serializar_configuracion()["horarios_comida"].items():
        inicio = datetime.combine(fecha_pedido, time.fromisoformat(rango["inicio"]), ZONA_HOSPITAL)
        fin = datetime.combine(fecha_pedido, time.fromisoformat(rango["fin"]), ZONA_HOSPITAL)
        if fin < inicio:
            fin += timedelta(days=1)
        if inicio <= ahora < fin:
            activas.add(comida)
    return activas
