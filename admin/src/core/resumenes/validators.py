"""Validación de filtros para los resúmenes de comidas."""

from core.authorizations.validators import validar_filtros_listado_autorizacion


def validar_filtros_resumen(args):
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
        agrupamiento = agrupamiento.strip().casefold()
        if agrupamiento == "día":
            agrupamiento = "dia"
        if agrupamiento not in {
            "dia", "semana", "mes", "sector", "comida", "tipo_menu"
        }:
            errores["agrupamiento"] = (
                "Debe ser dia, semana, mes, sector, comida o tipo_menu."
            )
    filtros["agrupamiento"] = agrupamiento
    return filtros, errores
