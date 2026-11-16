"""Validacion del cuerpo de la API de entregas."""

from core.authorizations.validators import ID_MAX, _validar_fecha, _validar_id, validar_filtros_autorizacion

CAMPOS_ENTREGA = {"pedido_id", "responsable", "personas"}
CAMPOS_SERVIDOR = {"fecha", "hora", "usuario_id", "tipo_menu_id"}
CAMPOS_RESUMEN = {"fecha", "tipo_comida_id", "tipo_comida", "sector_id", "sector"}


def _es_id(valor):
    return isinstance(valor, int) and not isinstance(valor, bool) and 0 < valor <= ID_MAX


def _validar_responsable(valor, errores):
    if valor is None:
        return None
    if not isinstance(valor, dict):
        errores["responsable"] = "Debe ser una persona registrada o un tercero."
        return None
    permitidos = {"personal_id", "dni", "nombre", "apellido"}
    for campo in set(valor) - permitidos:
        errores[f"responsable.{campo}"] = "El campo no esta permitido."
    if "personal_id" in valor:
        if set(valor) != {"personal_id"} or not _es_id(valor.get("personal_id")):
            errores["responsable.personal_id"] = "Debe ser un identificador positivo."
        return {"personal_id": valor.get("personal_id")}
    dni = str(valor.get("dni", "")).strip()
    nombre = str(valor.get("nombre", "")).strip()
    apellido = str(valor.get("apellido", "")).strip()
    if not dni.isascii() or not dni.isdigit() or not 1 <= len(dni) <= 20:
        errores["responsable.dni"] = "El DNI del tercero no es valido."
    if not 1 <= len(nombre) <= 50:
        errores["responsable.nombre"] = "El nombre del tercero es obligatorio."
    if not 1 <= len(apellido) <= 50:
        errores["responsable.apellido"] = "El apellido del tercero es obligatorio."
    return {"dni": dni, "nombre": nombre, "apellido": apellido}


def validar_entrega(datos):
    """Valida personas, comidas seleccionadas y responsable del retiro."""
    if not isinstance(datos, dict):
        return {}, {"general": "El cuerpo debe ser un objeto JSON."}
    errores = {}
    for campo in datos:
        if campo in CAMPOS_SERVIDOR:
            errores[campo] = "Lo completa el servidor; no debe enviarse."
        elif campo not in CAMPOS_ENTREGA:
            errores[campo] = "El campo no esta permitido."

    personas = datos.get("personas")
    if not isinstance(personas, list) or not personas:
        errores["personas"] = "Debe enviarse una lista no vacia de personas."
        personas = []
    vistos = set()
    seleccionadas = []
    for indice, persona in enumerate(personas):
        clave = f"personas[{indice}]"
        if not isinstance(persona, dict):
            errores[clave] = "Debe ser un objeto JSON."
            continue
        if set(persona) != {"personal_id", "comidas"}:
            errores[clave] = "Solo se admiten personal_id y comidas."
        personal_id = persona.get("personal_id")
        if not _es_id(personal_id):
            errores[f"{clave}.personal_id"] = "Debe ser un identificador positivo."
            continue
        if personal_id in vistos:
            errores[f"{clave}.personal_id"] = "La persona esta repetida."
        vistos.add(personal_id)
        comidas = persona.get("comidas")
        if not isinstance(comidas, list) or not comidas:
            errores[f"{clave}.comidas"] = "Debe seleccionar al menos una comida."
            continue
        comidas_vistas = set()
        for comida in comidas:
            if not _es_id(comida):
                errores[f"{clave}.comidas"] = "Cada comida debe ser un identificador positivo."
                continue
            if comida in comidas_vistas:
                errores[f"{clave}.comidas"] = "No se puede repetir una comida."
            comidas_vistas.add(comida)
            seleccionadas.append({"personal_id": personal_id, "tipo_comida_id": comida})

    responsable = _validar_responsable(datos.get("responsable"), errores)
    if len(vistos) > 1 and responsable is None:
        errores["responsable"] = "El responsable es obligatorio para retiros grupales."
    if errores:
        return {}, errores
    return {"pedido_id": datos.get("pedido_id"), "personas": seleccionadas, "responsable": responsable}, {}


def validar_filtros_resumen_entregas(args):
    """Valida filtros del resumen de entregas."""
    errores = {campo: "El filtro no esta permitido." for campo in args if campo not in CAMPOS_RESUMEN}
    filtros = {}
    if args.get("fecha") is not None:
        fecha = _validar_fecha(args["fecha"])
        if fecha is None:
            errores["fecha"] = "Formato de fecha invalido."
        else:
            filtros["fecha"] = fecha
    for campo, alias in (("tipo_comida_id", "tipo_comida"), ("sector_id", "sector")):
        valor = args.get(campo, args.get(alias))
        if valor is None:
            continue
        identificado = _validar_id(valor)
        if identificado is None:
            errores[campo] = "Debe ser un identificador positivo."
        else:
            filtros[campo] = identificado
    return filtros, errores


def validar_filtros_entregas(args):
    """Valida fecha, sector, comida y paginacion del listado."""
    permitidos = {"fecha", "sector_id", "tipo_comida_id", "page"}
    errores = {campo: "El filtro no esta permitido." for campo in args if campo not in permitidos}
    base, errores_base = validar_filtros_autorizacion({campo: args[campo] for campo in permitidos if campo in args})
    errores.update(errores_base)
    return {"fecha": base["fecha"], "sector_id": base["sector_id"], "tipo_comida_id": base["tipo_comida_id"], "pagina": base["pagina"]}, errores
