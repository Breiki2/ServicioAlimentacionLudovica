"""Alcance por rol y presentación de los resúmenes de comidas."""

from datetime import date, timedelta
from io import StringIO
import csv

from core.constants import ROL_JEFE_SERVICIO
from core.pedidos.queries import obtener_sector_activo_de_jefe
from core.resumenes.queries import consultar_cantidades_comidas, nombres_de_grupos


COLUMNAS_RESUMEN = {
    "pedidas": "Pedidas",
    "regulares": "Pedidas regulares",
    "excepciones": "Pedidas por excepción",
    "sin_condicion": "Pedidas sin condición",
    "autorizadas": "Autorizadas",
    "entregadas": "Entregadas",
    "diferencia": "Diferencia",
    "diferencia_pedidas_autorizadas": "Pedidas − autorizadas",
    "diferencia_autorizadas_entregadas": "Autorizadas − entregadas",
}
CRITERIOS_FECHA = {"dia", "semana", "mes"}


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
        "reports": ("pedidas", "autorizadas", "entregadas"),
        "indicators": (
            "pedidas", "regulares", "excepciones", "sin_condicion",
            "autorizadas", "entregadas",
        ),
    }[tipo]
    totales = {campo: 0 for campo in campos}
    grupos = {}
    agrupamiento = filtros.get("agrupamiento")
    criterios = agrupamiento.split(",") if agrupamiento else []
    for fila in consultar_cantidades_comidas(filtros):
        for campo in campos:
            totales[campo] += fila[campo]
        if not criterios:
            continue
        grupo = tuple(_valor_grupo(criterio, fila[criterio]) for criterio in criterios)
        cantidades = grupos.setdefault(
            grupo, {campo: 0 for campo in campos}
        )
        for campo in campos:
            cantidades[campo] += fila[campo]

    resultado = _comparar_cantidades(totales, campos)
    if criterios:
        resultado["agrupamiento"] = agrupamiento
        nombres = []
        if tipo in {"reports", "indicators"}:
            nombres = [
                nombres_de_grupos(criterio, {grupo[i] for grupo in grupos})
                for i, criterio in enumerate(criterios)
            ]
        resultado["grupos"] = []
        for grupo in sorted(grupos):
            fila = {
                "grupo": grupo[0] if len(grupo) == 1 else list(grupo),
                **_comparar_cantidades(grupos[grupo], campos),
            }
            if nombres:
                fila["etiqueta"] = " - ".join(
                    date.fromisoformat(valor).strftime("%d/%m/%Y")
                    if criterio in CRITERIOS_FECHA else catalogo.get(valor, f"Grupo {valor}")
                    for criterio, valor, catalogo in zip(criterios, grupo, nombres)
                )
            resultado["grupos"].append(fila)
    return resultado, 200


def generar_csv_resumen(resultado):
    """Exporta los mismos agregados del JSON, protegiendo etiquetas de texto."""
    campos = [campo for campo in COLUMNAS_RESUMEN if campo in resultado]
    salida = StringIO(newline="")
    escritor = csv.writer(salida)
    escritor.writerow(["Grupo", *[COLUMNAS_RESUMEN[c] for c in campos]])
    filas = resultado.get("grupos", [{"etiqueta": "Total del período", **resultado}])
    for fila in filas:
        etiqueta = str(fila.get("etiqueta", fila.get("grupo", "")))
        if etiqueta.lstrip().startswith(("=", "+", "-", "@")):
            etiqueta = "'" + etiqueta
        escritor.writerow([etiqueta, *[fila[c] for c in campos]])
    return salida.getvalue()


def _valor_grupo(criterio, valor):
    """Devuelve el identificador o la fecha de inicio del período agrupado."""
    if criterio not in CRITERIOS_FECHA:
        return valor
    fecha = date.fromisoformat(str(valor))
    if criterio == "semana":
        fecha -= timedelta(days=fecha.weekday())
    elif criterio == "mes":
        fecha = fecha.replace(day=1)
    return fecha.isoformat()


def _comparar_cantidades(cantidades, campos):
    """Agrega la diferencia cuando el resumen compara dos cantidades."""
    resultado = dict(cantidades)
    if len(campos) == 2:
        resultado["diferencia"] = cantidades[campos[0]] - cantidades[campos[1]]
    if "regulares" in resultado:
        resultado["diferencia_pedidas_autorizadas"] = (
            cantidades["pedidas"] - cantidades["autorizadas"]
        )
        resultado["diferencia_autorizadas_entregadas"] = (
            cantidades["autorizadas"] - cantidades["entregadas"]
        )
    return resultado
