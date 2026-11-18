"""Validaciones de entrada para crear, consultar y modificar pedidos."""

from datetime import date

PERIODICIDADES_VALIDAS = {"diaria", "semanal", "mensual"}
COMIDAS_VALIDAS = {"desayuno", "almuerzo", "merienda", "cena"}
ID_MAX = 2_147_483_647


def _validar_id_persona(valor):
    """Normaliza un identificador positivo."""
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        numero = valor
    elif isinstance(valor, str) and valor.strip().isascii() and valor.strip().isdigit():
        numero = int(valor.strip())
    else:
        return None
    return numero if 0 < numero <= ID_MAX else None


def _validar_fecha_iso(valor):
    """Convierte una fecha ISO en date."""
    if not isinstance(valor, str):
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        return None


def _validar_comidas(valores, campo):
    """Valida una lista de nombres de comidas sin repetidos."""
    errores = {}
    comidas = []
    if not isinstance(valores, list) or not valores:
        return [], {campo: "Indica al menos una comida."}
    for indice, nombre in enumerate(valores):
        normalizado = nombre.strip().lower() if isinstance(nombre, str) else ""
        clave = f"{campo}.{indice}"
        if normalizado not in COMIDAS_VALIDAS:
            errores[clave] = "El tipo de comida no es valido."
        elif normalizado in comidas:
            errores[clave] = "La comida esta repetida."
        else:
            comidas.append(normalizado)
    return comidas, errores


def _validar_personas(personas_entrada):
    """Valida personas y las comidas elegidas para cada una."""
    errores = {}
    personas = []
    if not isinstance(personas_entrada, list) or not personas_entrada:
        return [], {"personas": "Indica al menos una persona."}

    personas_vistas = set()
    for indice, entrada in enumerate(personas_entrada):
        clave = f"personas.{indice}"
        if not isinstance(entrada, dict):
            errores[clave] = "Debe ser un objeto con person_id y comidas."
            continue
        permitidos = {"person_id", "comidas"}
        for campo in set(entrada) - permitidos:
            errores[f"{clave}.{campo}"] = "El campo no esta permitido."
        persona_id = _validar_id_persona(entrada.get("person_id"))
        if persona_id is None:
            errores[f"{clave}.person_id"] = "El ID de persona no es valido."
        elif persona_id in personas_vistas:
            errores[f"{clave}.person_id"] = "La persona esta repetida."
        else:
            personas_vistas.add(persona_id)

        comidas, errores_comidas = _validar_comidas(
            entrada.get("comidas"), f"{clave}.comidas"
        )
        errores.update(errores_comidas)
        if persona_id is not None and not errores_comidas:
            personas.append({"person_id": persona_id, "comidas": comidas})
    return personas, errores


def _validar_excluidos(valores):
    """Valida fechas puntuales excluidas del rango."""
    errores = {}
    excluidos = []
    if valores is None:
        return excluidos, errores
    if not isinstance(valores, list):
        return [], {"excluidos": "Debe ser una lista de fechas."}
    for indice, valor in enumerate(valores):
        fecha = _validar_fecha_iso(valor)
        if fecha is None:
            errores[f"excluidos.{indice}"] = "La fecha debe tener formato AAAA-MM-DD."
        elif fecha in excluidos:
            errores[f"excluidos.{indice}"] = "La fecha esta repetida."
        else:
            excluidos.append(fecha)
    return excluidos, errores


def validar_datos_pedido(entrada):
    """Valida el contrato de una programacion periodica nominada."""
    if not isinstance(entrada, dict):
        return {}, {"general": "El cuerpo debe ser un objeto JSON."}

    errores = {}
    permitidos = {
        "periodicidad", "fecha", "fecha_inicio", "fecha_fin", "excluidos", "personas"
    }
    for campo in set(entrada) - permitidos:
        if campo == "sector_id":
            errores[campo] = "El sector se obtiene del usuario autenticado."
        else:
            errores[campo] = "El campo no esta permitido."

    periodicidad = entrada.get("periodicidad")
    periodicidad = periodicidad.strip().lower() if isinstance(periodicidad, str) else ""
    if periodicidad not in PERIODICIDADES_VALIDAS:
        errores["periodicidad"] = "La periodicidad debe ser diaria, semanal o mensual."

    tiene_fecha = "fecha" in entrada
    tiene_rango = "fecha_inicio" in entrada or "fecha_fin" in entrada
    fecha_inicio = fecha_fin = None
    if tiene_fecha and tiene_rango:
        errores["fecha"] = "Usa una fecha puntual o un rango, pero no ambos."
    elif tiene_fecha:
        fecha_inicio = _validar_fecha_iso(entrada.get("fecha"))
        fecha_fin = fecha_inicio
        if fecha_inicio is None:
            errores["fecha"] = "La fecha debe tener formato AAAA-MM-DD."
    elif tiene_rango:
        fecha_inicio = _validar_fecha_iso(entrada.get("fecha_inicio"))
        fecha_fin = _validar_fecha_iso(entrada.get("fecha_fin"))
        if fecha_inicio is None:
            errores["fecha_inicio"] = "La fecha debe tener formato AAAA-MM-DD."
        if fecha_fin is None:
            errores["fecha_fin"] = "La fecha debe tener formato AAAA-MM-DD."
        if fecha_inicio and fecha_fin and fecha_inicio > fecha_fin:
            errores["fecha_fin"] = "La fecha final no puede ser anterior a la inicial."
    else:
        errores["fecha"] = "Indica una fecha o un rango de fechas."

    excluidos, errores_excluidos = _validar_excluidos(entrada.get("excluidos"))
    errores.update(errores_excluidos)
    personas, errores_personas = _validar_personas(entrada.get("personas"))
    errores.update(errores_personas)
    return {
        "periodicidad": periodicidad,
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "excluidos": excluidos,
        "personas": personas,
    }, errores


def validar_reemplazo_pedido(entrada):
    """Valida el reemplazo completo de personas y comidas de un pedido."""
    if not isinstance(entrada, dict):
        return [], {"general": "El cuerpo debe ser un objeto JSON."}
    personas, errores = _validar_personas(entrada.get("personas"))
    for campo in set(entrada) - {"personas", "fecha_modificacion"}:
        errores[campo] = "El campo no esta permitido."
    return personas, errores


def validar_alcance_eliminacion(args):
    """Valida el alcance opcional del borrado: la serie (defecto) o el día."""
    alcance = args.get("alcance")
    if alcance is None:
        return "serie", {}
    if alcance != "dia":
        return None, {"alcance": "El alcance debe ser dia."}
    return "dia", {}


def validar_filtros_pedidos(args):
    """Valida filtros y paginacion del listado de pedidos."""
    errores = {}
    permitidos = {"fecha_desde", "fecha_hasta", "tipo_comida_id", "tipo_menu_id", "estado", "page"}
    for campo in set(args) - permitidos:
        errores[campo] = "El filtro no esta permitido."

    fechas = {}
    for campo in ("fecha_desde", "fecha_hasta"):
        valor = args.get(campo)
        fechas[campo] = _validar_fecha_iso(valor) if valor is not None else None
        if valor is not None and fechas[campo] is None:
            errores[campo] = "La fecha debe tener formato AAAA-MM-DD."
    if fechas["fecha_desde"] and fechas["fecha_hasta"] and fechas["fecha_desde"] > fechas["fecha_hasta"]:
        errores["fecha_hasta"] = "La fecha hasta no puede ser anterior a la fecha desde."

    ids = {}
    for campo in ("tipo_comida_id", "tipo_menu_id"):
        valor = args.get(campo)
        ids[campo] = _validar_id_persona(valor) if valor is not None else None
        if valor is not None and ids[campo] is None:
            errores[campo] = "El filtro debe ser un identificador positivo valido."

    estados = {"confirmado", "autorizado", "rechazado"}
    recibido = args.get("estado")
    estado = recibido.strip().lower() if isinstance(recibido, str) else None
    if recibido is not None and estado not in estados:
        errores["estado"] = "El estado debe ser confirmado, autorizado o rechazado."

    pagina = _validar_id_persona(args.get("page", "1"))
    if pagina is None:
        errores["page"] = "La pagina debe ser un entero positivo."
    return {**fechas, **ids, "estado": estado, "pagina": pagina}, errores
