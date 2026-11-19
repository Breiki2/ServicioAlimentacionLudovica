"""Validación de filtros para los resúmenes de comidas."""

from core.authorizations.validators import validar_filtros_listado_autorizacion


CRITERIOS = {"dia", "semana", "mes", "sector", "comida", "tipo_menu"}


def validar_filtros_resumen(args, *, indicadores=False):
    """Valida filtros combinables y formato sin permitir paginación."""
    filtros, errores = validar_filtros_listado_autorizacion(
        {
            campo: valor for campo, valor in args.items()
            if campo not in {"agrupamiento", "formato"}
        }
    )
    if "page" in args:
        errores["page"] = "El filtro no está permitido en el resumen."
    filtros.pop("pagina", None)
    if "formato" in args:
        if args["formato"] != "csv":
            errores["formato"] = "Usá csv."
        for campo in ("fecha_desde", "fecha_hasta"):
            if not filtros[campo]:
                errores[campo] = "Indicá un rango de fechas para exportar."
    agrupamiento = args.get("agrupamiento")
    if agrupamiento is not None:
        criterios = [
            "dia" if valor.strip().casefold() == "día" else valor.strip().casefold()
            for valor in agrupamiento.split(",")
        ]
        if any(criterio not in CRITERIOS for criterio in criterios):
            errores["agrupamiento"] = "Usá dia, semana, mes, sector, comida o tipo_menu."
        elif len(criterios) != len(set(criterios)) or (not indicadores and len(criterios) > 1):
            errores["agrupamiento"] = (
                "Elegí criterios sin repetirlos." if indicadores
                else "Este resumen admite un solo criterio."
            )
        agrupamiento = ",".join(criterios)
    filtros["agrupamiento"] = agrupamiento
    return filtros, errores
