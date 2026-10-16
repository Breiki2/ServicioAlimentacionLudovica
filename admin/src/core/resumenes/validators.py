"""Validación de filtros para los resúmenes de comidas."""

from core.authorizations.validators import validar_filtros_autorizacion


def validar_filtros_resumen(args):
    """Valida fecha/rango, sector, comida, menú y agrupamiento sin paginar."""
    filtros, errores = validar_filtros_autorizacion(
        {
            campo: valor for campo, valor in args.items()
            if campo != "agrupamiento"
        }
    )
    for campo in ("estado", "page"):
        if campo in args:
            errores[campo] = "El filtro no está permitido en el resumen."
    filtros.pop("estado", None)
    filtros.pop("pagina", None)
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
