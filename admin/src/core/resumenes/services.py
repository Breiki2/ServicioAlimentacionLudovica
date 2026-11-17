"""Alcance por rol y presentación de los resúmenes de comidas."""

from datetime import date, timedelta
from io import StringIO
import csv

from core.constants import ROL_JEFE_SERVICIO
from core.pedidos.queries import obtener_sector_activo_de_jefe
from core.resumenes.queries import consultar_cantidades_comidas, nombres_de_grupos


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
        if tipo in {"reports", "indicators"}:
            nombres = nombres_de_grupos(agrupamiento, list(grupos))
            for fila in resultado["grupos"]:
                grupo = fila["grupo"]
                fila["etiqueta"] = (
                    date.fromisoformat(grupo).strftime("%d/%m/%Y")
                    if agrupamiento in {"dia", "semana", "mes"}
                    else nombres.get(grupo, f"Grupo {grupo}")
                )
    return resultado, 200


def generar_csv_resumen(resultado):
    """Exporta los mismos agregados del JSON, protegiendo etiquetas de texto."""
    campos = [c for c in (
        "pedidas", "regulares", "excepciones", "sin_condicion",
        "autorizadas", "entregadas", "diferencia",
        "diferencia_pedidas_autorizadas", "diferencia_autorizadas_entregadas",
    ) if c in resultado]
    titulos = {
        "regulares": "Pedidas regulares", "excepciones": "Pedidas por excepción",
        "sin_condicion": "Pedidas sin condición",
        "diferencia_pedidas_autorizadas": "Pedidas − autorizadas",
        "diferencia_autorizadas_entregadas": "Autorizadas − entregadas",
    }
    salida = StringIO(newline="")
    escritor = csv.writer(salida)
    escritor.writerow(["Grupo", *[titulos.get(c, c.capitalize()) for c in campos]])
    filas = resultado.get("grupos", [{"etiqueta": "Total del período", **resultado}])
    for fila in filas:
        etiqueta = str(fila.get("etiqueta", fila.get("grupo", "")))
        if etiqueta.lstrip().startswith(("=", "+", "-", "@")):
            etiqueta = "'" + etiqueta
        escritor.writerow([etiqueta, *[fila[c] for c in campos]])
    return salida.getvalue()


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
