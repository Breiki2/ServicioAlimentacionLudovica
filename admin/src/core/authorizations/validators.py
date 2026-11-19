"""Validadores de entradas de la API de autorizaciones."""

from datetime import date, datetime, timezone


ID_MAX = 2_147_483_647
ESTADOS_PEDIDO = {"confirmado", "autorizado", "rechazado"}


def _validar_fecha(valor):
    """Convierte una fecha ISO estricta o devuelve None."""
    if (
        not isinstance(valor, str)
        or len(valor) != 10
        or valor[4] != "-"
        or valor[7] != "-"
    ):
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        return None


def _validar_id(valor):
    """Convierte un entero positivo dentro del rango de la base."""
    if not isinstance(valor, str):
        return None
    texto = valor.strip()
    if not texto.isascii() or not texto.isdigit():
        return None
    numero = int(texto)
    return numero if 0 < numero <= ID_MAX else None


def validar_filtros_autorizacion(args):
    """Valida filtros de consulta, fecha puntual y paginación."""
    errores = {}
    campos_permitidos = {
        "fecha",
        "fecha_desde",
        "fecha_hasta",
        "sector_id",
        "tipo_comida_id",
        "tipo_menu_id",
        "estado",
        "page",
    }
    for campo in args:
        if campo not in campos_permitidos:
            errores[campo] = "El filtro no está permitido."

    fecha = args.get("fecha")
    fecha_desde = args.get("fecha_desde")
    fecha_hasta = args.get("fecha_hasta")
    if fecha is not None and (
        fecha_desde is not None or fecha_hasta is not None
    ):
        errores["fecha"] = "Usá fecha o rango, pero no ambos."

    fechas = {}
    for campo, valor in (
        ("fecha", fecha),
        ("fecha_desde", fecha_desde),
        ("fecha_hasta", fecha_hasta),
    ):
        fechas[campo] = _validar_fecha(valor) if valor is not None else None
        if valor is not None and fechas[campo] is None:
            errores[campo] = "La fecha debe tener formato AAAA-MM-DD."

    inicio = fechas["fecha"] or fechas["fecha_desde"]
    fin = fechas["fecha"] or fechas["fecha_hasta"]
    if inicio is not None and fin is not None and inicio > fin:
        errores["fecha_hasta"] = (
            "La fecha hasta no puede ser anterior a la fecha desde."
        )

    ids = {}
    for campo in ("sector_id", "tipo_comida_id", "tipo_menu_id"):
        valor = args.get(campo)
        ids[campo] = _validar_id(valor) if valor is not None else None
        if valor is not None and ids[campo] is None:
            errores[campo] = (
                "Debe ser un identificador entero positivo válido."
            )

    estado = args.get("estado")
    if estado is not None:
        estado = estado.strip().casefold() if isinstance(estado, str) else ""
        if estado not in ESTADOS_PEDIDO:
            errores["estado"] = (
                "El estado debe ser confirmado, autorizado o rechazado."
            )

    pagina = _validar_id(args.get("page", "1"))
    if pagina is None:
        errores["page"] = "La página debe ser un entero positivo."

    filtros = {
        **fechas,
        **ids,
        "estado": estado,
        "pagina": pagina,
    }
    return filtros, errores


DIAS_MAX_CALENDARIO = 366
CONDICIONES = {"todas", "regular", "excepcion"}


def validar_filtros_listado_autorizacion(args):
    """Agrega la condición Regular/Excepción a los filtros comunes.

    Se valida aparte porque el validador base también lo usan endpoints
    que no filtran por condición.
    """
    parametros = {
        campo: valor for campo, valor in args.items() if campo != "condicion"
    }
    filtros, errores = validar_filtros_autorizacion(parametros)
    condicion = args.get("condicion", "todas")
    condicion = (
        condicion.strip().casefold() if isinstance(condicion, str) else ""
    )
    if condicion not in CONDICIONES:
        errores["condicion"] = (
            "La condición debe ser todas, regular o excepcion."
        )
    filtros["condicion"] = condicion
    return filtros, errores


ORDENES_PEDIDOS = {"nombre", "apellido", "dni", "fecha", "sector", "estado"}


def validar_filtros_pedidos_autorizacion(args, *, permitir_orden=True):
    """Valida la búsqueda nominada y el orden del listado de pedidos."""
    personas = {"dni", "nombre", "apellido"}
    extras = personas | ({"orden", "direccion"} if permitir_orden else set())
    filtros, errores = validar_filtros_listado_autorizacion(
        {campo: valor for campo, valor in args.items() if campo not in extras}
    )
    for campo in personas:
        valor = args.get(campo, "").strip()
        if campo == "dni" and valor and (
            not valor.isascii() or not valor.isdigit() or len(valor) > 8
        ):
            errores[campo] = "Ingresá hasta 8 dígitos."
        elif len(valor) > 50:
            errores[campo] = "Ingresá hasta 50 caracteres."
        filtros[campo] = valor
    if permitir_orden:
        orden = args.get("orden", "fecha")
        direccion = args.get("direccion", "desc" if orden == "fecha" else "asc")
        if orden not in ORDENES_PEDIDOS:
            errores["orden"] = "El criterio de orden no es válido."
        if direccion not in {"asc", "desc"}:
            errores["direccion"] = "La dirección debe ser asc o desc."
        filtros.update(orden=orden, direccion=direccion)
    return filtros, errores


def validar_filtros_fechas_autorizacion(args):
    """Valida el rango obligatorio y los filtros del calendario."""
    filtros, errores = validar_filtros_pedidos_autorizacion(args, permitir_orden=False)
    for campo in ("fecha", "page"):
        if campo in args:
            errores[campo] = "El filtro no está permitido."
    for campo in ("fecha_desde", "fecha_hasta"):
        if campo not in args:
            errores[campo] = "Indicá fecha desde y fecha hasta."
    desde, hasta = filtros["fecha_desde"], filtros["fecha_hasta"]
    if (
        desde is not None
        and hasta is not None
        and (hasta - desde).days >= DIAS_MAX_CALENDARIO
    ):
        errores["fecha_hasta"] = (
            f"El rango no puede superar {DIAS_MAX_CALENDARIO} días."
        )
    filtros.pop("pagina")
    filtros.pop("fecha")
    return filtros, errores


MOTIVO_MIN = 3
MOTIVO_MAX = 255


def validar_rechazo(datos):
    """Normaliza el motivo de rechazo, que es obligatorio."""
    motivo = datos.get("motivo") if isinstance(datos, dict) else None
    if not isinstance(motivo, str) or not motivo.strip():
        return None, {"motivo": "Indicá el motivo del rechazo."}
    motivo = " ".join(motivo.split())
    if len(motivo) < MOTIVO_MIN:
        return None, {
            "motivo": f"El motivo debe tener al menos {MOTIVO_MIN} caracteres."
        }
    if len(motivo) > MOTIVO_MAX:
        return None, {
            "motivo": f"El motivo no puede superar {MOTIVO_MAX} caracteres."
        }
    return motivo, {}


def validar_version_pedido(datos):
    """Valida la fecha de modificación que el cliente leyó del pedido.

    Devuelve un datetime con zona horaria (UTC si llegó sin zona) o None con
    el error correspondiente.
    """
    valor = datos.get("fecha_modificacion") if isinstance(datos, dict) else None
    if not isinstance(valor, str) or not valor.strip():
        return None, {
            "fecha_modificacion": "Indicá la fecha de modificación del pedido."
        }
    try:
        version = datetime.fromisoformat(valor.strip())
    except ValueError:
        return None, {
            "fecha_modificacion": "La fecha de modificación no es válida."
        }
    if version.tzinfo is None:
        version = version.replace(tzinfo=timezone.utc)
    return version, {}


def validar_decisiones_autorizacion(datos, *, permitir_sin_autorizadas=False):
    """Valida decisiones nominadas y devuelve IDs junto a su decisión.

    La primera autorización exige al menos una comida autorizada. Una
    corrección puede revocar todas las decisiones positivas.
    """
    errores = {}
    if not isinstance(datos, dict):
        return [], {"general": "El cuerpo debe ser un objeto JSON."}

    solicitudes = datos.get("solicitudes")
    if not isinstance(solicitudes, list) or not solicitudes:
        return [], {
            "solicitudes": "Debe enviarse una lista no vacía de solicitudes."
        }

    decisiones = []
    ids_vistos = set()
    for indice, elemento in enumerate(solicitudes):
        if not isinstance(elemento, dict):
            errores[f"solicitudes[{indice}]"] = "Debe ser un objeto JSON."
            continue

        solicitud_id = elemento.get("solicitud_id")
        autorizada = elemento.get("autorizada")
        if (
            isinstance(solicitud_id, bool)
            or not isinstance(solicitud_id, int)
            or solicitud_id < 1
        ):
            errores[f"solicitudes[{indice}].solicitud_id"] = (
                "Debe ser un entero positivo."
            )
        elif solicitud_id in ids_vistos:
            errores[f"solicitudes[{indice}].solicitud_id"] = (
                "La solicitud está repetida."
            )
        else:
            ids_vistos.add(solicitud_id)

        if not isinstance(autorizada, bool):
            errores[f"solicitudes[{indice}].autorizada"] = (
                "Debe ser un valor booleano."
            )

        if (
            isinstance(solicitud_id, int)
            and not isinstance(solicitud_id, bool)
            and solicitud_id > 0
            and isinstance(autorizada, bool)
        ):
            decisiones.append(
                {"solicitud_id": solicitud_id, "autorizada": autorizada}
            )

    if errores:
        return [], errores
    if not permitir_sin_autorizadas and not any(
        decision["autorizada"] for decision in decisiones
    ):
        return [], {
            "solicitudes": "Seleccioná al menos una comida para autorizar."
        }
    return decisiones, {}
