"""Preparación de datos CSV de autorizaciones nominadas."""

from collections import defaultdict
from io import StringIO
import csv

from core.authorizations.validators import validar_filtros_autorizacion
from core.comidas_autorizadas.queries import consultar_comidas_autorizadas


def validar_filtros_exportacion(args):
    """Valida un rango cerrado y los filtros comunes de autorizaciones."""
    parametros = dict(args)
    parametros.pop("formato", None)
    agrupamiento = parametros.pop("agrupamiento", None)
    condicion = parametros.pop("condicion", "todas").strip().casefold()
    filtros, errores = validar_filtros_autorizacion(parametros)
    if not filtros["fecha_desde"] or not filtros["fecha_hasta"]:
        errores["fecha"] = "Indicá fecha desde y fecha hasta."
    if "fecha" in parametros or "page" in parametros:
        errores["general"] = "Usá un rango de fechas sin paginación."
    if condicion not in {"todas", "regular", "excepcion"}:
        errores["condicion"] = "La condición debe ser todas, regular o excepcion."
    if agrupamiento not in (None, "sector_comida_menu"):
        errores["agrupamiento"] = "El agrupamiento debe ser sector_comida_menu."
    filtros["condicion"] = condicion
    return filtros, errores


def _celda(valor):
    """Evita que una hoja de cálculo interprete texto como fórmula."""
    texto = str(valor)
    return "'" + texto if texto.lstrip().startswith(("=", "+", "-", "@")) else texto


def agrupar_totales(filas):
    """Cuenta autorizaciones por sector, comida y menú histórico."""
    totales = defaultdict(int)
    for _, _, _, sector, comida, menu, _ in filas:
        totales[(sector.nombre, comida.nombre, menu.nombre, sector.id, comida.id, menu.id)] += 1
    return [
        {"sector_id": sector_id, "sector": sector, "comida_id": comida_id, "comida": comida, "tipo_menu_id": menu_id, "tipo_menu": menu, "cantidad_autorizada": cantidad}
        for (sector, comida, menu, sector_id, comida_id, menu_id), cantidad in sorted(totales.items())
    ]


def obtener_totales(filtros):
    """Obtiene el desglose equivalente a la exportación de autorizadas."""
    filas, _ = consultar_comidas_autorizadas(filtros)
    return agrupar_totales(filas)


def generar_csv(filtros, detalle):
    """Genera filas completas, separadas por fecha y menú histórico."""
    filas, _ = consultar_comidas_autorizadas(filtros)
    salida = StringIO(newline="")
    escritor = csv.writer(salida)
    if detalle:
        escritor.writerow(["fecha", "apellido y nombre", "dni", "sector", "desayuno", "almuerzo", "merienda", "cena", "tipo de menú"])
        personas = {}
        for _, pedido, persona, sector, comida, menu, _ in filas:
            clave = (pedido.fecha_pedido.date(), persona.id, sector.id, menu.id)
            fila = personas.setdefault(clave, [clave[0].isoformat(), _celda(f"{persona.apellido}, {persona.nombre}"), persona.dni, _celda(sector.nombre), "", "", "", "", _celda(menu.nombre)])
            indice = {"desayuno": 4, "almuerzo": 5, "merienda": 6, "cena": 7}.get(comida.nombre.strip().casefold())
            if indice is not None:
                fila[indice] = "Sí"
        escritor.writerows(personas.values())
    else:
        escritor.writerow(["sector_id", "sector", "comida_id", "comida", "tipo_menu_id", "tipo de menú", "cantidad autorizada"])
        for fila in agrupar_totales(filas):
            escritor.writerow([fila["sector_id"], _celda(fila["sector"]), fila["comida_id"], _celda(fila["comida"]), fila["tipo_menu_id"], _celda(fila["tipo_menu"]), fila["cantidad_autorizada"]])
    return salida.getvalue()
