from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from core.database import db
from core.constants import (
    ROL_JEFE_SERVICIO,
    ROL_ADMINISTRADOR,
    ROL_SERVICIO_ALIMENTACION,
    TIPO_PERSONAL_RESIDENTE,
    PAGE_SIZE_DEFAULT,
)
from core.models.jefe_sector import jefes_sector
from core.models.personal import Personal
from core.personal import queries
from core.personal.queries import (
    find_personal_by_id,
    listar_personal,
    get_personal_by_dni_excluyendo_id,
)
from core.personal.validators import validar_personal
from core.sectores.services import obtener_sector_utilizable
from core.users.queries import find_sector_id_by_user_id

MSG_DNI_DUPLICADO = "Ya existe una persona registrada con ese DNI."
MSG_TIPO_PERSONAL_INEXISTENTE = "El tipo de personal seleccionado no existe."
MSG_TIPO_MENU_INEXISTENTE = "El tipo de menú seleccionado no existe."
MSG_SECTOR_OBLIGATORIO = "El Personal Fijo debe estar asociado a un sector."
MSG_CONFLICTO = "No se pudo registrar a la persona por un cambio simultáneo en los datos. Intentá de nuevo."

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
        ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION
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
            return False, (
                "El Jefe de Servicio solo puede dar de baja Personal Fijo "
                "de su propio sector."
            ), 403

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
        return True, (
            f"{identificacion} se desactivó y se conserva su historial."
        ), 200
    return True, f"{identificacion} se dio de baja correctamente.", 200


def crear_personal(dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id):
    """Registra una persona del hospital para que pueda incorporarse a pedidos nominados.
    Retorna una tupla (personal, errores) """
    datos, errores = validar_personal(
        dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id
    )

    tipo_personal = None
    if "tipo_personal_id" not in errores:
        tipo_personal = queries.get_tipo_personal_by_id(datos["tipo_personal_id"])
        if tipo_personal is None:
            errores["tipo_personal_id"] = MSG_TIPO_PERSONAL_INEXISTENTE

    if "tipo_menu_id" not in errores and queries.get_tipo_menu_by_id(datos["tipo_menu_id"]) is None:
        errores["tipo_menu_id"] = MSG_TIPO_MENU_INEXISTENTE

    if "dni" not in errores and queries.get_personal_by_dni(datos["dni"]):
        errores["dni"] = MSG_DNI_DUPLICADO

    if tipo_personal is not None:
        if tipo_personal.nombre == TIPO_PERSONAL_RESIDENTE:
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


def obtener_listado_personal(filtros: dict, usuario_actual: dict, pagina: int = 1) -> dict:
    """Obtiene el listado de personal filtrado y paginado.

    Aplica la regla de negocio para Jefe de Servicio (forzando su sector + residentes).

    Args:
        filtros (dict): Filtros de búsqueda (dni, nombre, sector_id, tipo_personal_id, activo, orden, direccion).
        usuario_actual (dict): Datos del usuario autenticado (extraídos de la sesión).
        pagina (int): Número de página (1-indexed).

    Returns:
        dict: Diccionario con `personnel` (lista serializada) y `paginacion`.
    """
    por_pagina = PAGE_SIZE_DEFAULT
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
        personnel_data.append({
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
            "fecha_creacion": p.fecha_creacion.isoformat() if p.fecha_creacion else None,
        })

    return {
        "personnel": personnel_data,
        "paginacion": {
            "total": total,
            "pagina": pagina,
            "por_pagina": por_pagina,
            "total_paginas": total_paginas,
        },
    }


def modificar_personal(personal_id: int, datos_raw: dict, current_user: dict) -> tuple[Personal | None, dict, int]:
    """Modifica la ficha de una persona registrada del hospital.

    Args:
        personal_id (int): ID de la persona a modificar.
        datos_raw (dict): Datos completos recibidos en la solicitud JSON.
        current_user (dict): Datos del usuario autenticado (extraídos de la sesión).

    Returns:
        tuple: (personal_actualizado, dict_errores, codigo_http_status).
    """
    personal = find_personal_by_id(personal_id)
    if not personal or personal.fecha_eliminacion is not None:
        return None, {"general": "La persona no existe."}, 404

    # --- Verificación de Permisos por Rol ---
    rol_usuario = current_user.get("rol") if current_user else None
    if rol_usuario not in (ROL_ADMINISTRADOR, ROL_SERVICIO_ALIMENTACION, ROL_JEFE_SERVICIO):
        return None, {"general": "Solo un Administrador, Servicio de Alimentación o Jefe de Servicio puede modificar personal."}, 403

    # --- Reglas específicas para Jefe de Servicio ---
    if rol_usuario == ROL_JEFE_SERVICIO:
        usuario_id = current_user.get("id")
        stmt_jefe = select(jefes_sector.c.sector_id).where(
            jefes_sector.c.usuario_id == usuario_id
        )
        sector_id_jefe = db.session.scalar(stmt_jefe)

        # Regla 1: Un Jefe de Servicio no puede modificar a una persona de tipo Residente
        if personal.tipo_personal.nombre == TIPO_PERSONAL_RESIDENTE:
            return None, {"general": "Un Jefe de Servicio no puede modificar personas de tipo Residente."}, 403

        # Regla 2: Un Jefe de Servicio solo puede modificar personal de su propio sector
        if sector_id_jefe is None or personal.sector_id != sector_id_jefe:
            return None, {"general": "Un Jefe de Servicio solo puede modificar personal de su propio sector."}, 403

        # Regla 3: Un Jefe de Servicio no puede convertir a Residente ni trasladar a otro sector
        tipo_personal_destino_id = datos_raw.get("tipo_personal_id")
        if tipo_personal_destino_id is not None:
            tipo_personal_destino = queries.get_tipo_personal_by_id(tipo_personal_destino_id)
            if tipo_personal_destino and tipo_personal_destino.nombre == TIPO_PERSONAL_RESIDENTE:
                return None, {"general": "Un Jefe de Servicio no puede convertir personal a Residente."}, 403

        nuevo_sector_id = datos_raw.get("sector_id")
        if nuevo_sector_id is not None and str(nuevo_sector_id).strip() != "":
            try:
                if int(nuevo_sector_id) != sector_id_jefe:
                    return None, {"general": "Un Jefe de Servicio no puede trasladar personal a otro sector."}, 403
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
        tipo_personal = queries.get_tipo_personal_by_id(datos["tipo_personal_id"])
        if tipo_personal is None:
            errores["tipo_personal_id"] = MSG_TIPO_PERSONAL_INEXISTENTE

    if "tipo_menu_id" not in errores and queries.get_tipo_menu_by_id(datos["tipo_menu_id"]) is None:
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

