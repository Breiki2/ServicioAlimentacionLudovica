"""Alcance por rol y presentación de los resúmenes de comidas."""

from datetime import date, timedelta

from core.constants import ROL_JEFE_SERVICIO
from core.pedidos.queries import obtener_sector_activo_de_jefe
from core.resumenes.queries import consultar_cantidades_comidas


def obtener_resumen_comidas(filtros, usuario, tipo):
    """Limita al Jefe a su sector y compara cantidades totales y agrupadas."""
    filtros = dict(filtros)
    if usuario.rol.nombre == ROL_JEFE_SERVICIO:
        sector = obtener_sector_activo_de_jefe(usuario.id)
        if sector is None:
            return {"error": "El Jefe no tiene un sector activo."}, 403
        if filtros.get("sector_id") not in (None, sector.id):
            return {"error": "Solo podés consultar tu sector."}, 403
        filtros["sector_id"] = sector.id

    campos = {
        "requests": ("pedidas",),
        "authorizations": ("pedidas", "autorizadas"),
        "deliveries": ("autorizadas", "entregadas"),
    }[tipo]
    totales = {campo: 0 for campo in campos}
    grupos = {}
    agrupamiento = filtros.get("agrupamiento")
    for fila in consultar_cantidades_comidas(filtros):
        for campo in campos:
            totales[campo] += fila[campo]
        if agrupamiento is None:
            continue
        grupo = fila["grupo"]
        if agrupamiento in ("dia", "semana", "mes"):
            grupo = date.fromisoformat(str(grupo))
            if agrupamiento == "semana":
                grupo -= timedelta(days=grupo.weekday())
            elif agrupamiento == "mes":
                grupo = grupo.replace(day=1)
            grupo = grupo.isoformat()
        cantidades = grupos.setdefault(
            grupo, {campo: 0 for campo in campos}
        )
        for campo in campos:
            cantidades[campo] += fila[campo]

    resultado = _comparar_cantidades(totales, campos)
    if agrupamiento is not None:
        resultado["agrupamiento"] = agrupamiento
        resultado["grupos"] = [
            {"grupo": grupo, **_comparar_cantidades(grupos[grupo], campos)}
            for grupo in sorted(grupos)
        ]
    return resultado, 200


def _comparar_cantidades(cantidades, campos):
    """Agrega la diferencia cuando el resumen compara dos cantidades."""
    resultado = dict(cantidades)
    if len(campos) == 2:
        resultado["diferencia"] = cantidades[campos[0]] - cantidades[campos[1]]
    return resultado
