"""Servicios del dominio de personal: altas, ediciones, bajas e importación
CSV.
"""

import csv
import io
import unicodedata

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from core.database import db
from core.constants import (
    ROL_JEFE_SERVICIO,
    ROL_ADMINISTRADOR,
    ROL_SERVICIO_ALIMENTACION,
    TIPO_PERSONAL_RESIDENTE,
)
from core.models.jefe_sector import jefes_sector
from core.models.personal import Personal
from core.models.sector import Sector
from core.models.tipo_menu import TipoMenu
from core.models.tipo_personal import TipoPersonal
from core.personal import queries
from core.personal.queries import (
    find_personal_by_id,
    listar_personal,
    get_personal_by_dni_excluyendo_id,
)
from core.personal.validators import validar_personal, _validar_id
from core.configuracion.services import obtener_elementos_por_pagina
from core.sectores.services import obtener_sector_utilizable
from core.users.queries import find_sector_id_by_user_id

MSG_DNI_DUPLICADO = "Ya existe una persona registrada con ese DNI."
MSG_TIPO_PERSONAL_INEXISTENTE = "El tipo de personal seleccionado no existe."
MSG_TIPO_MENU_INEXISTENTE = "El tipo de menú seleccionado no existe."
MSG_SECTOR_OBLIGATORIO = "El Personal Fijo debe estar asociado a un sector."
MSG_CONFLICTO = "No se pudo registrar a la persona por un cambio simultáneo en los datos. Intentá de nuevo."

CSV_COLUMNAS_PERSONAL = (
    "dni",
    "nombre",
    "apellido",
    "estado",
    "tipo_personal",
    "tipo_menu",
    "sector",
)


def soft_delete_personal(
    personal_id: int, usuario_actual: dict
) -> tuple[bool, str, int]:
    """Retira una persona de uso respetando permisos y su información histórica.

    Sin historial realiza una baja lógica; con solicitudes o retiros solamente
    la desactiva. El sector del Jefe se consulta en la base de datos.

    Returns:
        tuple[bool, str, int]: Éxito, mensaje y código del resultado.
    """
    if not usuario_actual:
        return False, "No autenticado.", 401
    rol = usuario_actual.get("rol")
    if rol not in (
        ROL_ADMINISTRADOR,
        ROL_JEFE_SERVICIO,
        ROL_SERVICIO_ALIMENTACION,
    ):
        return False, "No tiene permisos para dar de baja personal.", 403

    personal = find_personal_by_id(personal_id)
    if personal is None or personal.is_deleted:
        return False, "La persona no existe.", 404

    if rol == ROL_JEFE_SERVICIO:
        sector_id = find_sector_id_by_user_id(usuario_actual.get("id"))
        if (
            personal.tipo_personal.nombre == TIPO_PERSONAL_RESIDENTE
            or sector_id is None
            or personal.sector_id != sector_id
        ):
            return (
                False,
                (
                    "El Jefe de Servicio solo puede dar de baja Personal Fijo "
                    "de su propio sector."
                ),
                403,
            )

    tiene_historial = queries.tiene_historial_personal(personal.id)
    identificacion = (
        f"{personal.apellido}, {personal.nombre} (DNI {personal.dni})"
    )
    personal.estado = False
    personal.fecha_modificacion = func.now()
    if not tiene_historial:
        personal.delete()
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return False, "No se pudo guardar la baja. Intentá de nuevo.", 409

    if tiene_historial:
        return (
            True,
            (f"{identificacion} se desactivó y se conserva su historial."),
            200,
        )
    return True, f"{identificacion} se dio de baja correctamente.", 200


def crear_personal(
    dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id
):
    """Registra una persona del hospital para que pueda incorporarse a pedidos nominados.
    Retorna una tupla (personal, errores)"""
    datos, errores = validar_personal(
        dni,
        nombre,
        apellido,
        estado,
        tipo_personal_id,
        tipo_menu_id,
        sector_id,
    )

    tipo_personal = None
    if "tipo_personal_id" not in errores:
        tipo_personal = queries.get_tipo_personal_by_id(
            datos["tipo_personal_id"]
        )
        if tipo_personal is None:
            errores["tipo_personal_id"] = MSG_TIPO_PERSONAL_INEXISTENTE

    if (
        "tipo_menu_id" not in errores
        and queries.get_tipo_menu_by_id(datos["tipo_menu_id"]) is None
    ):
        errores["tipo_menu_id"] = MSG_TIPO_MENU_INEXISTENTE

    if "dni" not in errores and queries.get_personal_by_dni(datos["dni"]):
        errores["dni"] = MSG_DNI_DUPLICADO

    if tipo_personal is not None:
        if tipo_personal.nombre == TIPO_PERSONAL_RESIDENTE:
            # El sector no aplica a Residentes: se descarta cualquier valor
            # recibido y se persiste NULL, igual que en el alta manual.
            datos["sector_id"] = None
            errores.pop("sector_id", None)
        elif "sector_id" not in errores:
            if datos["sector_id"] is None:
                errores["sector_id"] = MSG_SECTOR_OBLIGATORIO
            else:
                _, error_sector = obtener_sector_utilizable(datos["sector_id"])
                if error_sector:
                    errores["sector_id"] = error_sector

    if errores:
        return None, errores

    personal = Personal(**datos)
    db.session.add(personal)
    try:
        db.session.commit()
    except IntegrityError:
        # Otro request registró el mismo DNI entre la verificación y el commit.
        db.session.rollback()
        if queries.get_personal_by_dni(datos["dni"]):
            return None, {"dni": MSG_DNI_DUPLICADO}
        return None, {"general": MSG_CONFLICTO}

    return personal, {}


def obtener_listado_personal(
    filtros: dict, usuario_actual: dict, pagina: int = 1
) -> dict:
    """Obtiene el listado de personal filtrado y paginado.

    Aplica la regla de negocio para Jefe de Servicio (forzando su sector + residentes).

    Args:
        filtros (dict): Filtros de búsqueda (dni, nombre, sector_id, tipo_personal_id, activo, orden, direccion).
        usuario_actual (dict): Identidad validada por la capa de entrada.
        pagina (int): Número de página (1-indexed).

    Returns:
        dict: Diccionario con `personnel` (lista serializada) y `paginacion`.
    """
    por_pagina = obtener_elementos_por_pagina()
    pagina = max(1, pagina)

    # Determinar si el usuario autenticado es Jefe de Servicio para forzar su sector
    es_jefe_servicio = False
    sector_id_jefe = None
    if usuario_actual and usuario_actual.get("rol") == ROL_JEFE_SERVICIO:
        es_jefe_servicio = True
        usuario_id = usuario_actual.get("id")
        stmt_jefe = select(jefes_sector.c.sector_id).where(
            jefes_sector.c.usuario_id == usuario_id
        )
        sector_id_jefe = db.session.scalar(stmt_jefe)

    personas, total = listar_personal(
        dni=filtros.get("dni"),
        nombre=filtros.get("nombre"),
        sector_id=filtros.get("sector_id"),
        tipo_personal_id=filtros.get("tipo_personal_id"),
        activo=filtros.get("activo", True),  # por defecto activos
        es_jefe_servicio=es_jefe_servicio,
        sector_id_jefe=sector_id_jefe,
        orden=filtros.get("orden", "apellido_nombre"),
        direccion=filtros.get("direccion", "asc"),
        pagina=pagina,
        por_pagina=por_pagina,
    )

    total_paginas = (total + por_pagina - 1) // por_pagina if total > 0 else 1

    personnel_data = []
    for p in personas:
        personnel_data.append(
            {
                "id": p.id,
                "dni": p.dni,
                "nombre": p.nombre,
                "apellido": p.apellido,
                "estado": "activo" if p.estado else "inactivo",
                "activo": p.estado,
                "tipo_personal": {
                    "id": p.tipo_personal.id,
                    "nombre": p.tipo_personal.nombre,
                },
                "tipo_menu": {
                    "id": p.tipo_menu.id,
                    "nombre": p.tipo_menu.nombre,
                },
                "sector": (
                    {"id": p.sector.id, "nombre": p.sector.nombre}
                    if p.sector
                    else None
                ),
                "fecha_creacion": (
                    p.fecha_creacion.isoformat() if p.fecha_creacion else None
                ),
            }
        )

    return {
        "personnel": personnel_data,
        "paginacion": {
            "total": total,
            "pagina": pagina,
            "por_pagina": por_pagina,
            "total_paginas": total_paginas,
        },
    }


def modificar_personal(
    personal_id: int, datos_raw: dict, current_user: dict
) -> tuple[Personal | None, dict, int]:
    """Modifica la ficha de una persona registrada del hospital.

    Args:
        personal_id (int): ID de la persona a modificar.
        datos_raw (dict): Datos completos recibidos en la solicitud JSON.
        current_user (dict): Identidad validada por la capa de entrada.

    Returns:
        tuple: (personal_actualizado, dict_errores, codigo_http_status).
    """
    personal = find_personal_by_id(personal_id)
    if not personal or personal.fecha_eliminacion is not None:
        return None, {"general": "La persona no existe."}, 404

    # --- Verificación de Permisos por Rol ---
    rol_usuario = current_user.get("rol") if current_user else None
    if rol_usuario not in (
        ROL_ADMINISTRADOR,
        ROL_SERVICIO_ALIMENTACION,
        ROL_JEFE_SERVICIO,
    ):
        return (
            None,
            {
                "general": "Solo un Administrador, Servicio de Alimentación o Jefe de Servicio puede modificar personal."
            },
            403,
        )

    # --- Reglas específicas para Jefe de Servicio ---
    if rol_usuario == ROL_JEFE_SERVICIO:
        usuario_id = current_user.get("id")
        stmt_jefe = select(jefes_sector.c.sector_id).where(
            jefes_sector.c.usuario_id == usuario_id
        )
        sector_id_jefe = db.session.scalar(stmt_jefe)

        # Regla 1: Un Jefe de Servicio no puede modificar a una persona de tipo Residente
        if personal.tipo_personal.nombre == TIPO_PERSONAL_RESIDENTE:
            return (
                None,
                {
                    "general": "Un Jefe de Servicio no puede modificar personas de tipo Residente."
                },
                403,
            )

        # Regla 2: Un Jefe de Servicio solo puede modificar personal de su propio sector
        if sector_id_jefe is None or personal.sector_id != sector_id_jefe:
            return (
                None,
                {
                    "general": "Un Jefe de Servicio solo puede modificar personal de su propio sector."
                },
                403,
            )

        # Regla 3: Un Jefe de Servicio no puede convertir a Residente ni trasladar a otro sector
        tipo_personal_destino_id = datos_raw.get("tipo_personal_id")
        if tipo_personal_destino_id is not None:
            tipo_id = _validar_id(tipo_personal_destino_id)
            tipo_personal_destino = (
                queries.get_tipo_personal_by_id(tipo_id) if tipo_id else None
            )
            if (
                tipo_personal_destino
                and tipo_personal_destino.nombre == TIPO_PERSONAL_RESIDENTE
            ):
                return (
                    None,
                    {
                        "general": "Un Jefe de Servicio no puede convertir personal a Residente."
                    },
                    403,
                )

        nuevo_sector_id = datos_raw.get("sector_id")
        if nuevo_sector_id is not None and str(nuevo_sector_id).strip() != "":
            try:
                if int(nuevo_sector_id) != sector_id_jefe:
                    return (
                        None,
                        {
                            "general": "Un Jefe de Servicio no puede trasladar personal a otro sector."
                        },
                        403,
                    )
            except (ValueError, TypeError):
                pass

    # --- Validar formato y obligatoriedad de datos recibidos ---
    datos, errores = validar_personal(
        datos_raw.get("dni"),
        datos_raw.get("nombre"),
        datos_raw.get("apellido"),
        datos_raw.get("estado"),
        datos_raw.get("tipo_personal_id"),
        datos_raw.get("tipo_menu_id"),
        datos_raw.get("sector_id"),
    )

    # --- Validar existencia de TipoPersonal, TipoMenu y Sector ---
    tipo_personal = None
    if "tipo_personal_id" not in errores:
        tipo_personal = queries.get_tipo_personal_by_id(
            datos["tipo_personal_id"]
        )
        if tipo_personal is None:
            errores["tipo_personal_id"] = MSG_TIPO_PERSONAL_INEXISTENTE

    if (
        "tipo_menu_id" not in errores
        and queries.get_tipo_menu_by_id(datos["tipo_menu_id"]) is None
    ):
        errores["tipo_menu_id"] = MSG_TIPO_MENU_INEXISTENTE

    # --- Regla Transición Fijo / Residente ---
    if tipo_personal is not None:
        if tipo_personal.nombre == TIPO_PERSONAL_RESIDENTE:
            # Para Residente, el sector_id se establece como None (guardando NULL en la columna de la BD)
            datos["sector_id"] = None
            errores.pop("sector_id", None)
        elif "sector_id" not in errores:
            if datos["sector_id"] is None:
                errores["sector_id"] = MSG_SECTOR_OBLIGATORIO
            else:
                _, error_sector = obtener_sector_utilizable(datos["sector_id"])
                if error_sector:
                    errores["sector_id"] = error_sector

    if errores:
        return None, errores, 400

    # --- Validar Unicidad de DNI (excluyendo a la propia persona) ---
    otra_persona = get_personal_by_dni_excluyendo_id(datos["dni"], personal_id)
    if otra_persona:
        return None, {"dni": MSG_DNI_DUPLICADO}, 409

    # --- Actualizar Ficha de Personal ---
    personal.dni = datos["dni"]
    personal.nombre = datos["nombre"]
    personal.apellido = datos["apellido"]
    personal.estado = datos["estado"]
    personal.tipo_personal_id = datos["tipo_personal_id"]
    personal.tipo_menu_id = datos["tipo_menu_id"]
    personal.sector_id = datos["sector_id"]  # None se guarda como NULL en BD
    personal.fecha_modificacion = func.now()

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if get_personal_by_dni_excluyendo_id(datos["dni"], personal_id):
            return None, {"dni": MSG_DNI_DUPLICADO}, 409
        return None, {"general": MSG_CONFLICTO}, 400

    return personal, {}, 200


class ImportacionCsvError(ValueError):
    """Indica que el archivo CSV no cumple el formato estructural esperado."""


def crear_personal_operativo(datos, usuario):
    """Crea personal con el alcance del rol operativo validado en el servidor."""
    if usuario.get("rol") not in (
        ROL_JEFE_SERVICIO,
        ROL_SERVICIO_ALIMENTACION,
    ):
        return None, {"general": "No autorizado para registrar personal."}, 403
    datos = dict(datos)
    if usuario["rol"] == ROL_JEFE_SERVICIO:
        tipo_id = _validar_id(datos.get("tipo_personal_id"))
        tipo = queries.get_tipo_personal_by_id(tipo_id) if tipo_id else None
        if tipo and tipo.nombre == TIPO_PERSONAL_RESIDENTE:
            return None, {"general": "Un Jefe no puede crear Residentes."}, 403
        sector_id = find_sector_id_by_user_id(usuario["id"])
        if sector_id is None:
            return (
                None,
                {"general": "El Jefe no tiene un sector asignado."},
                403,
            )
        datos["sector_id"] = sector_id
    persona, errores = crear_personal(
        datos.get("dni"),
        datos.get("nombre"),
        datos.get("apellido"),
        datos.get("estado", True),
        datos.get("tipo_personal_id"),
        datos.get("tipo_menu_id"),
        datos.get("sector_id"),
    )
    if errores:
        return (
            None,
            errores,
            409 if errores.get("dni") == MSG_DNI_DUPLICADO else 400,
        )
    return persona, {}, 201


def obtener_personal_visible(personal_id, usuario):
    """Consulta una ficha sin exponer personal de otro sector a un Jefe."""
    persona = queries.find_personal_by_id(personal_id)
    if persona is None or persona.fecha_eliminacion is not None:
        return None, "La persona no existe.", 404
    if usuario["rol"] == ROL_JEFE_SERVICIO:
        sector_id = find_sector_id_by_user_id(usuario["id"])
        es_residente = persona.tipo_personal.nombre == TIPO_PERSONAL_RESIDENTE
        if not es_residente and (
            sector_id is None or persona.sector_id != sector_id
        ):
            return (
                None,
                "Solo podés consultar personal de tu sector y residentes.",
                403,
            )
    return persona, None, 200


def serializar_personal(persona):
    """Convierte la ficha a datos públicos para la respuesta JSON."""
    return {
        "id": persona.id,
        "dni": persona.dni,
        "nombre": persona.nombre,
        "apellido": persona.apellido,
        "estado": "activo" if persona.estado else "inactivo",
        "activo": persona.estado,
        "tipo_personal": {
            "id": persona.tipo_personal.id,
            "nombre": persona.tipo_personal.nombre,
        },
        "tipo_menu": {
            "id": persona.tipo_menu.id,
            "nombre": persona.tipo_menu.nombre,
        },
        "sector": (
            {"id": persona.sector.id, "nombre": persona.sector.nombre}
            if persona.sector
            else None
        ),
        "fecha_creacion": persona.fecha_creacion.isoformat(),
        "fecha_modificacion": persona.fecha_modificacion.isoformat(),
    }


def obtener_personal_sector(filtros, pagina=1):
    """Lista solo personal del sector ya autorizado, sin incluir residentes."""
    return obtener_listado_personal(
        filtros, usuario_actual=None, pagina=pagina
    )


def importar_personal_csv(archivo):
    """Importa personal desde un archivo CSV y devuelve un informe por fila.

    Cada fila se procesa de forma independiente mediante ``crear_personal``.
    De esta forma la importación reutiliza las mismas validaciones del alta
    manual y un rechazo no impide procesar las filas restantes.

    Args:
        archivo: Archivo binario o de texto con el contenido CSV.

    Returns:
        dict: Cantidades de filas procesadas, importadas y rechazadas, junto
        con el detalle de cada rechazo.

    Raises:
        ImportacionCsvError: Si el archivo no tiene un formato CSV válido o
        no contiene la cabecera obligatoria.
    """
    contenido = archivo.read()
    if isinstance(contenido, bytes):
        try:
            contenido = contenido.decode("utf-8-sig")
        except UnicodeDecodeError as error:
            raise ImportacionCsvError(
                "El archivo debe estar codificado en UTF-8."
            ) from error
    elif not isinstance(contenido, str):
        raise ImportacionCsvError("No se pudo leer el contenido del archivo.")

    lector = csv.reader(io.StringIO(contenido, newline=""), strict=True)
    try:
        cabecera = next(lector)
    except StopIteration as error:
        raise ImportacionCsvError("El archivo CSV está vacío.") from error
    except csv.Error as error:
        raise ImportacionCsvError(
            "El archivo CSV no tiene un formato válido."
        ) from error

    cabecera = [columna.strip() for columna in cabecera]
    if tuple(cabecera) != CSV_COLUMNAS_PERSONAL:
        esperado = ",".join(CSV_COLUMNAS_PERSONAL)
        raise ImportacionCsvError(
            f"La cabecera del CSV no es válida. Se esperaba: {esperado}."
        )

    try:
        filas = [(lector.line_num, fila) for fila in lector]
    except csv.Error as error:
        raise ImportacionCsvError(
            "El archivo CSV no tiene un formato válido."
        ) from error

    informe = {
        "procesados": 0,
        "importados": 0,
        "rechazados": 0,
        "rechazos": [],
    }
    catalogos = _catalogos_para_importacion()

    for numero_linea, valores in filas:
        informe["procesados"] += 1
        if len(valores) != len(CSV_COLUMNAS_PERSONAL):
            _agregar_rechazo(
                informe,
                numero_linea,
                valores[0] if valores else None,
                "La cantidad de columnas de la fila no coincide con la cabecera.",
            )
            continue

        datos = dict(zip(CSV_COLUMNAS_PERSONAL, valores))
        datos_resueltos, errores_resolucion = _resolver_fila_csv(
            datos, catalogos
        )
        try:
            _, errores = crear_personal(
                datos_resueltos["dni"],
                datos_resueltos["nombre"],
                datos_resueltos["apellido"],
                datos_resueltos["estado"],
                datos_resueltos["tipo_personal_id"],
                datos_resueltos["tipo_menu_id"],
                datos_resueltos["sector_id"],
            )
            errores.update(errores_resolucion)
        except Exception:
            # La sesión debe quedar limpia para que un problema aislado no
            # impida intentar las filas posteriores.
            db.session.rollback()
            errores = {
                "general": "No se pudo registrar la persona por un error de base de datos."
            }

        if errores:
            motivos = list(errores.values())
            _agregar_rechazo(informe, numero_linea, datos["dni"], motivos)
        else:
            informe["importados"] += 1

    informe["rechazados"] = len(informe["rechazos"])
    return informe


def _normalizar_nombre_csv(valor):
    """Normaliza un nombre de catálogo, también sin tildes."""
    texto = unicodedata.normalize("NFD", valor.strip().casefold())
    texto = "".join(
        caracter
        for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )
    return " ".join(texto.split())


def _catalogos_para_importacion():
    """Carga los catálogos necesarios para resolver nombres del CSV."""
    tipos_personal = db.session.scalars(
        select(TipoPersonal).order_by(TipoPersonal.id)
    )
    tipos_menu = db.session.scalars(select(TipoMenu).order_by(TipoMenu.id))
    sectores = db.session.scalars(
        select(Sector)
        .where(Sector.fecha_eliminacion.is_(None))
        .order_by(Sector.id)
    )
    return {
        "tipo_personal": {
            _normalizar_nombre_csv(tipo.nombre): tipo for tipo in tipos_personal
        },
        "tipo_menu": {
            _normalizar_nombre_csv(menu.nombre): menu for menu in tipos_menu
        },
        "sector": {
            _normalizar_nombre_csv(sector.nombre): sector for sector in sectores
        },
    }


def _resolver_fila_csv(datos, catalogos):
    """Convierte nombres de catálogo de una fila CSV a IDs internos."""
    nombre_tipo = _normalizar_nombre_csv(datos["tipo_personal"])
    nombre_menu = _normalizar_nombre_csv(datos["tipo_menu"])
    nombre_sector = _normalizar_nombre_csv(datos["sector"])
    tipo_personal = catalogos["tipo_personal"].get(nombre_tipo)
    tipo_menu = catalogos["tipo_menu"].get(nombre_menu)
    sector = catalogos["sector"].get(nombre_sector)
    errores = {}

    if nombre_tipo and tipo_personal is None:
        errores["tipo_personal_id"] = MSG_TIPO_PERSONAL_INEXISTENTE
    if nombre_menu and tipo_menu is None:
        errores["tipo_menu_id"] = MSG_TIPO_MENU_INEXISTENTE

    es_residente = tipo_personal and (
        _normalizar_nombre_csv(tipo_personal.nombre)
        == _normalizar_nombre_csv(TIPO_PERSONAL_RESIDENTE)
    )
    if es_residente:
        sector_id = None
    elif nombre_sector and sector is None:
        errores["sector_id"] = "El sector seleccionado no existe."
        sector_id = None
    else:
        sector_id = sector.id if sector else datos["sector"]

    return {
        "dni": datos["dni"],
        "nombre": datos["nombre"],
        "apellido": datos["apellido"],
        "estado": datos["estado"],
        "tipo_personal_id": tipo_personal.id if tipo_personal else None,
        "tipo_menu_id": tipo_menu.id if tipo_menu else None,
        "sector_id": sector_id,
    }, errores


def _agregar_rechazo(informe, numero_linea, dni, motivos):
    """Agrega un rechazo normalizado al informe de importación."""
    if isinstance(motivos, str):
        motivos = [motivos]
    informe["rechazos"].append(
        {
            "linea": numero_linea,
            "dni": dni,
            "motivos": motivos,
        }
    )
    informe["rechazados"] = len(informe["rechazos"])
