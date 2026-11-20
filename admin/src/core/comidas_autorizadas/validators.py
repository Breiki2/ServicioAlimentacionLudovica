"""Validación de filtros de la consulta de comidas autorizadas."""

from datetime import date

from core.authorizations.validators import validar_filtros_autorizacion

FILTROS_LISTADO = (
    "fecha", "dni", "nombre", "sector_id", "tipo_comida_id", "solo_pendientes",
    "page",
)
FILTROS_KIOSCO = (
    "fecha", "dni", "nombre", "sector_id", "tipo_comida_id", "estados", "page",
)
ESTADOS_KIOSCO_VALIDOS = ("pendiente", "entregada", "no_autorizada")
VALORES_SOLO_PENDIENTES = {
    "true": True,
    "1": True,
    "false": False,
    "0": False,
}


def validar_filtros_comidas_autorizadas(args):
    """Valida los filtros del listado y exige al menos uno de búsqueda.

    Reutiliza la validación de fecha, IDs y página de autorizaciones; DNI y
    nombre/apellido son búsquedas parciales con las reglas de personal.

    Args:
        args (Mapping): Parámetros de query recibidos.

    Returns:
        tuple[dict, dict]: Filtros normalizados y errores por campo.
    """
    errores = {
        campo: "El filtro no está permitido."
        for campo in args
        if campo not in FILTROS_LISTADO
    }
    base, errores_base = validar_filtros_autorizacion(
        {
            campo: args[campo]
            for campo in ("fecha", "sector_id", "tipo_comida_id", "page")
            if campo in args
        }
    )
    errores.update(errores_base)
    filtros = {
        campo: base[campo]
        for campo in ("fecha", "sector_id", "tipo_comida_id", "pagina")
    }
    filtros["dni"] = args.get("dni", "").strip()
    filtros["nombre"] = args.get("nombre", "").strip()
    solo_pendientes = args.get("solo_pendientes")
    if solo_pendientes is None:
        filtros["solo_pendientes"] = None
    else:
        clave = str(solo_pendientes).strip().lower()
        if clave not in VALORES_SOLO_PENDIENTES:
            errores["solo_pendientes"] = (
                "El filtro solo_pendientes debe ser true o false."
            )
            filtros["solo_pendientes"] = None
        else:
            filtros["solo_pendientes"] = VALORES_SOLO_PENDIENTES[clave]
    if filtros["dni"] and (
        not filtros["dni"].isascii()
        or not filtros["dni"].isdigit()
        or len(filtros["dni"]) > 8
    ):
        errores["dni"] = "El filtro de DNI debe contener hasta 8 dígitos."
    if len(filtros["nombre"]) > 101:
        errores["nombre"] = "El filtro de nombre es demasiado largo."
    if not errores and not any(
        filtros[campo]
        for campo in ("fecha", "dni", "nombre", "sector_id", "tipo_comida_id")
    ):
        errores["general"] = (
            "Debe enviarse al menos un filtro: fecha, dni, nombre, "
            "sector_id o tipo_comida_id."
        )
    return filtros, errores


def validar_fecha_comidas_persona(args):
    """Valida la fecha opcional de la consulta por persona.

    Args:
        args (Mapping): Parámetros de query recibidos.

    Returns:
        tuple[date | None, dict]: La fecha pedida (hoy si no se envía) y
        los errores por campo.
    """
    errores = {
        campo: "El filtro no está permitido."
        for campo in args
        if campo != "fecha"
    }
    if "fecha" not in args:
        return date.today(), errores
    base, errores_base = validar_filtros_autorizacion({"fecha": args["fecha"]})
    errores.update(errores_base)
    return base["fecha"], errores


def validar_filtros_kiosco(args):
    """Valida los filtros de `/api/kiosk-meals` incluido `estados` modular.

    Args:
        args (Mapping): Parámetros de query recibidos.

    Returns:
        tuple[dict, dict]: Filtros normalizados y errores por campo.
    """
    errores = {
        campo: "El filtro no está permitido."
        for campo in args
        if campo not in FILTROS_KIOSCO
    }
    base, errores_base = validar_filtros_autorizacion(
        {
            campo: args[campo]
            for campo in ("fecha", "sector_id", "tipo_comida_id", "page")
            if campo in args
        }
    )
    errores.update(errores_base)
    filtros = {
        campo: base[campo]
        for campo in ("fecha", "sector_id", "tipo_comida_id", "pagina")
    }
    filtros["dni"] = args.get("dni", "").strip()
    filtros["nombre"] = args.get("nombre", "").strip()

    estados_raw = args.get("estados")
    if estados_raw is None:
        filtros["estados"] = list(ESTADOS_KIOSCO_VALIDOS)
    else:
        partes = [
            p.strip().lower()
            for p in str(estados_raw).split(",")
            if p.strip()
        ]
        invalidos = [p for p in partes if p not in ESTADOS_KIOSCO_VALIDOS]
        if not partes or invalidos:
            errores["estados"] = (
                "Los estados permitidos son pendiente, entregada y no_autorizada."
            )
            filtros["estados"] = []
        else:
            filtros["estados"] = list(dict.fromkeys(partes))

    if filtros["dni"] and (
        not filtros["dni"].isascii()
        or not filtros["dni"].isdigit()
        or len(filtros["dni"]) > 9
    ):
        errores["dni"] = "El filtro de DNI debe contener hasta 9 dígitos."
    if len(filtros["nombre"]) > 101:
        errores["nombre"] = "El filtro de nombre es demasiado largo."
    if not errores and not any(
        filtros[campo]
        for campo in ("fecha", "dni", "nombre", "sector_id", "tipo_comida_id")
    ):
        errores["general"] = (
            "Debe enviarse al menos un filtro: fecha, dni, nombre, "
            "sector_id o tipo_comida_id."
        )
    return filtros, errores
