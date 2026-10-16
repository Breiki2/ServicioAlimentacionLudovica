"""Validaciones de entrada para crear, consultar y modificar pedidos."""

from datetime import date


PERIODICIDADES_VALIDAS = {"diaria", "semanal", "mensual"}
COMIDAS_VALIDAS = {"desayuno", "almuerzo", "merienda", "cena"}
ID_MAX = 2_147_483_647


def _validar_id_persona(valor):
	"""Normaliza un ID positivo que pueda almacenarse en un INTEGER."""
	if isinstance(valor, bool):
		return None
	if isinstance(valor, int):
		numero = valor
	elif isinstance(valor, str):
		texto = valor.strip()
		if not texto.isascii() or not texto.isdigit():
			return None
		try:
			numero = int(texto)
		except ValueError:
			return None
	else:
		return None
	return numero if 0 < numero <= ID_MAX else None


def _validar_fecha_iso(valor):
	"""Convierte una fecha JSON ISO (AAAA-MM-DD) a `date`."""
	if not isinstance(valor, str):
		return None
	if len(valor) != 10 or valor[4] != "-" or valor[7] != "-":
		return None
	try:
		return date.fromisoformat(valor)
	except ValueError:
		return None


def validar_datos_pedido(entrada):
	"""Valida y normaliza el cuerpo JSON de creación de un pedido periódico.

	El formato esperado contiene `periodicidad`, `fecha` o el par
	`fecha_inicio`/`fecha_fin`, una lista `personas` de IDs y una lista
	`comidas` de nombres. La misma lista de personas se aplica a cada comida.
	Las validaciones de existencia/estado del personal, sector y cupos
	corresponden a los servicios porque requieren consultar la base.

	Returns:
		tuple[dict, dict]: Datos normalizados y errores indexados por campo.
	"""
	if not isinstance(entrada, dict):
		return {}, {"general": "El cuerpo debe ser un objeto JSON."}

	errores = {}
	campos_validos = {
		"periodicidad",
		"fecha",
		"fecha_inicio",
		"fecha_fin",
		"comidas",
		"personas",
	}
	for campo in entrada:
		if campo not in campos_validos:
			if campo == "sector_id":
				errores[campo] = "El sector se obtiene del usuario autenticado."
			else:
				errores[campo] = "El campo no está permitido."

	periodicidad = entrada.get("periodicidad")
	if isinstance(periodicidad, str):
		periodicidad = periodicidad.strip().lower()
	else:
		periodicidad = ""
	if periodicidad not in PERIODICIDADES_VALIDAS:
		errores["periodicidad"] = (
			"La periodicidad debe ser diaria, semanal o mensual."
		)

	fecha = entrada.get("fecha")
	fecha_inicio_raw = entrada.get("fecha_inicio")
	fecha_fin_raw = entrada.get("fecha_fin")
	tiene_fecha = "fecha" in entrada
	tiene_rango = "fecha_inicio" in entrada or "fecha_fin" in entrada

	fecha_inicio = None
	fecha_fin = None
	if tiene_fecha and tiene_rango:
		errores["fecha"] = (
			"Usá una fecha puntual o un rango, pero no ambos."
		)
	elif tiene_fecha:
		fecha_inicio = _validar_fecha_iso(fecha)
		if fecha_inicio is None:
			errores["fecha"] = "La fecha debe tener formato AAAA-MM-DD."
		fecha_fin = fecha_inicio
	elif tiene_rango:
		if "fecha_inicio" not in entrada:
			errores["fecha_inicio"] = "La fecha de inicio es obligatoria."
		else:
			fecha_inicio = _validar_fecha_iso(fecha_inicio_raw)
			if fecha_inicio is None:
				errores["fecha_inicio"] = (
					"La fecha debe tener formato AAAA-MM-DD."
				)
		if "fecha_fin" not in entrada:
			errores["fecha_fin"] = "La fecha de fin es obligatoria."
		else:
			fecha_fin = _validar_fecha_iso(fecha_fin_raw)
			if fecha_fin is None:
				errores["fecha_fin"] = "La fecha debe tener formato AAAA-MM-DD."
		if (
			fecha_inicio is not None
			and fecha_fin is not None
			and fecha_inicio > fecha_fin
		):
			errores["fecha_fin"] = (
				"La fecha de fin no puede ser anterior a la de inicio."
			)
	else:
		errores["fecha"] = "Indicá una fecha o un rango de fechas."

	comidas_entrada = entrada.get("comidas")
	comidas = []
	if not isinstance(comidas_entrada, list) or not comidas_entrada:
		errores["comidas"] = "Indicá una lista con al menos una comida."
	else:
		for indice, nombre in enumerate(comidas_entrada):
			nombre_normalizado = (
				nombre.strip().lower() if isinstance(nombre, str) else ""
			)
			campo = f"comidas.{indice}"
			if nombre_normalizado not in COMIDAS_VALIDAS:
				errores[campo] = "El tipo de comida no es válido."
			elif nombre_normalizado in comidas:
				errores[campo] = "La comida está repetida."
			else:
				comidas.append(nombre_normalizado)

	personas, errores_personas = _validar_personas(entrada.get("personas"))
	errores.update(errores_personas)
	datos = {
		"periodicidad": periodicidad,
		"fecha_inicio": fecha_inicio,
		"fecha_fin": fecha_fin,
		"comidas": comidas,
		"personas": personas,
	}
	return datos, errores


def _validar_personas(personas_entrada):
	"""Valida la lista nominada compartida por el alta y el reemplazo."""
	errores = {}
	personas = []
	if not isinstance(personas_entrada, list) or not personas_entrada:
		errores["personas"] = "Indicá una lista con al menos una persona."
	else:
		personas_vistas = set()
		for indice, persona_id_raw in enumerate(personas_entrada):
			persona_id = _validar_id_persona(persona_id_raw)
			if persona_id is None:
				errores[f"personas.{indice}"] = (
					"El ID de persona debe ser un entero positivo válido."
				)
			elif persona_id in personas_vistas:
				errores["personas"] = "No se puede repetir una persona en la lista."
			else:
				personas.append(persona_id)
				personas_vistas.add(persona_id)

	return personas, errores


def validar_reemplazo_pedido(entrada):
	"""Exige la lista completa de personas, sin campos de solo lectura."""
	if not isinstance(entrada, dict):
		return [], {"general": "El cuerpo debe ser un objeto JSON."}
	personas, errores = _validar_personas(entrada.get("personas"))
	for campo in entrada:
		if campo != "personas":
			errores[campo] = "El campo no está permitido."
	return personas, errores


def validar_filtros_pedidos(args):
	"""Valida filtros y paginación recibidos para consultar pedidos."""
	errores = {}
	campos_permitidos = {
		"fecha_desde",
		"fecha_hasta",
		"tipo_comida_id",
		"tipo_menu_id",
		"estado",
		"page",
	}
	for campo in args:
		if campo not in campos_permitidos:
			if campo == "sector_id":
				errores[campo] = "El sector se obtiene del usuario autenticado."
			else:
				errores[campo] = "El filtro no está permitido."

	fechas = {}
	for campo in ("fecha_desde", "fecha_hasta"):
		valor = args.get(campo)
		fechas[campo] = _validar_fecha_iso(valor) if valor is not None else None
		if valor is not None and fechas[campo] is None:
			errores[campo] = "La fecha debe tener formato AAAA-MM-DD."
	if (
		fechas["fecha_desde"] is not None
		and fechas["fecha_hasta"] is not None
		and fechas["fecha_desde"] > fechas["fecha_hasta"]
	):
		errores["fecha_hasta"] = (
			"La fecha hasta no puede ser anterior a la fecha desde."
		)

	ids = {}
	for campo in ("tipo_comida_id", "tipo_menu_id"):
		valor = args.get(campo)
		ids[campo] = _validar_id_persona(valor) if valor is not None else None
		if valor is not None and ids[campo] is None:
			errores[campo] = "El filtro debe ser un identificador positivo válido."

	estados = {
		"confirmado": "confirmado",
		"autorizado": "autorizado",
		"rechazado": "rechazado",
	}
	estado_recibido = args.get("estado")
	estado = (
		estados.get(estado_recibido.strip().lower())
		if isinstance(estado_recibido, str)
		else None
	)
	if estado_recibido is not None and estado is None:
		errores["estado"] = (
			"El estado debe ser confirmado, autorizado o rechazado."
		)

	pagina_raw = args.get("page", "1")
	pagina = _validar_id_persona(pagina_raw)
	if pagina is None:
		errores["page"] = "La página debe ser un entero positivo."

	filtros = {
		**fechas,
		**ids,
		"estado": estado,
		"pagina": pagina,
	}
	return filtros, errores
