"""Validación del cuerpo de la API de entregas."""

from core.authorizations.validators import ID_MAX, _validar_fecha, _validar_id, validar_filtros_autorizacion

CAMPOS_ENTREGA = {"pedido_id", "tipo_comida_id", "responsable_id", "personas"}
CAMPOS_SERVIDOR = {"fecha", "hora", "usuario_id"}
CAMPOS_RESUMEN = {
    "fecha",
    "tipo_comida_id",
    "tipo_comida",
    "sector_id",
    "sector",
}


def _es_id(valor):
    """Indica si el valor es un entero positivo dentro del rango de la base."""
    return (
        isinstance(valor, int)
        and not isinstance(valor, bool)
        and 0 < valor <= ID_MAX
    )


def validar_entrega(datos):
    """Valida comida, responsable y personas con el menú que retiran.

    Fecha, hora y usuario los completa el servidor: si el cliente los envía
    se rechazan.

    Args:
        datos (object): Cuerpo JSON recibido.

    Returns:
        tuple[dict, dict]: Datos normalizados y errores por campo.
    """
    if not isinstance(datos, dict):
        return {}, {"general": "El cuerpo debe ser un objeto JSON."}

    errores = {}
    for campo in datos:
        if campo in CAMPOS_SERVIDOR:
            errores[campo] = "Lo completa el servidor; no debe enviarse."
        elif campo not in CAMPOS_ENTREGA:
            errores[campo] = "El campo no está permitido."

    for campo in ("tipo_comida_id", "responsable_id"):
        if not _es_id(datos.get(campo)):
            errores[campo] = "Debe ser un identificador entero positivo."
    if "pedido_id" in datos and not _es_id(datos["pedido_id"]):
        errores["pedido_id"] = "Debe ser un identificador entero positivo."

    personas = datos.get("personas")
    if not isinstance(personas, list) or not personas:
        errores["personas"] = "Debe enviarse una lista no vacía de personas."
        personas = []

    vistos = set()
    for indice, persona in enumerate(personas):
        clave = f"personas[{indice}]"
        if not isinstance(persona, dict):
            errores[clave] = "Debe ser un objeto JSON."
            continue
        if set(persona) - {"personal_id", "tipo_menu_id"}:
            errores[clave] = "Solo se admiten personal_id y tipo_menu_id."
        personal_id = persona.get("personal_id")
        if not _es_id(personal_id):
            errores[f"{clave}.personal_id"] = (
                "Debe ser un identificador entero positivo."
            )
        elif personal_id in vistos:
            errores[f"{clave}.personal_id"] = "La persona está repetida."
        else:
            vistos.add(personal_id)
        if not _es_id(persona.get("tipo_menu_id")):
            errores[f"{clave}.tipo_menu_id"] = (
                "Debe ser un identificador entero positivo."
            )

    if errores:
        return {}, errores
    return {
        "pedido_id": datos.get("pedido_id"),
        "tipo_comida_id": datos["tipo_comida_id"],
        "responsable_id": datos["responsable_id"],
        "personas": [
            {
                "personal_id": persona["personal_id"],
                "tipo_menu_id": persona["tipo_menu_id"],
            }
            for persona in personas
        ],
    }, {}


def validar_filtros_resumen_entregas(args):
    """Valida los filtros de query para el resumen de entregas.

    Admite fecha (YYYY-MM-DD), tipo_comida_id o tipo_comida, y sector_id o sector.
    """
    errores = {}
    for campo in args:
        if campo not in CAMPOS_RESUMEN:
            errores[campo] = "El filtro no está permitido."

    filtros = {}

    fecha_raw = args.get("fecha")
    if fecha_raw is not None:
        fecha = _validar_fecha(fecha_raw)
        if fecha is None:
            errores["fecha"] = "Formato de fecha inválido (use AAAA-MM-DD)."
        else:
            filtros["fecha"] = fecha

    comida_id_raw = args.get("tipo_comida_id")
    comida_raw = args.get("tipo_comida")
    if comida_id_raw is not None:
        cid = _validar_id(comida_id_raw)
        if cid is None:
            errores["tipo_comida_id"] = (
                "Debe ser un identificador entero positivo."
            )
        else:
            filtros["tipo_comida_id"] = cid
    elif comida_raw is not None:
        if comida_raw.strip().isdigit():
            cid = _validar_id(comida_raw)
            if cid is None:
                errores["tipo_comida"] = (
                    "Debe ser un identificador entero positivo."
                )
            else:
                filtros["tipo_comida_id"] = cid
        else:
            from sqlalchemy import func, select
            from core.database import db
            from core.models import TipoComida

            stmt = select(TipoComida).where(
                func.lower(TipoComida.nombre) == comida_raw.strip().lower()
            )
            comida_obj = db.session.scalars(stmt).first()
            if comida_obj is None:
                errores["tipo_comida"] = "Tipo de comida no encontrado."
            else:
                filtros["tipo_comida_id"] = comida_obj.id

    sector_id_raw = args.get("sector_id")
    sector_raw = args.get("sector")
    if sector_id_raw is not None:
        sid = _validar_id(sector_id_raw)
        if sid is None:
            errores["sector_id"] = "Debe ser un identificador entero positivo."
        else:
            filtros["sector_id"] = sid
    elif sector_raw is not None:
        if sector_raw.strip().isdigit():
            sid = _validar_id(sector_raw)
            if sid is None:
                errores["sector"] = "Debe ser un identificador entero positivo."
            else:
                filtros["sector_id"] = sid
        else:
            from core.sectores.queries import get_sector_by_nombre

            sec_obj = get_sector_by_nombre(sector_raw.strip())
            if sec_obj is None:
                errores["sector"] = "Sector no encontrado."
            else:
                filtros["sector_id"] = sec_obj.id

    return filtros, errores
def validar_filtros_entregas(args):
    """Valida fecha, sector, comida y paginacion del listado."""
    permitidos = {"fecha", "sector_id", "tipo_comida_id", "page"}
    errores = {
        campo: "El filtro no esta permitido."
        for campo in args
        if campo not in permitidos
    }
    base, errores_base = validar_filtros_autorizacion(
        {campo: args[campo] for campo in permitidos if campo in args}
    )
    errores.update(errores_base)
    return {
        "fecha": base["fecha"],
        "sector_id": base["sector_id"],
        "tipo_comida_id": base["tipo_comida_id"],
        "pagina": base["pagina"],
    }, errores
