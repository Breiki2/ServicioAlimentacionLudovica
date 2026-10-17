"""Servicios del dominio de sectores: altas, ediciones, jefes y retiro."""

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from core.constants import ROL_JEFE_SERVICIO
from core.configuracion.services import obtener_elementos_por_pagina
from core.database import db
from core.models.sector import Sector
from core.sectores import queries
from core.sectores.validators import validar_ids_jefes, validar_sector

MSG_NOMBRE_DUPLICADO = "Ya existe un sector con ese nombre."
MSG_JEFE_INEXISTENTE = "Alguno de los responsables seleccionados no existe."
MSG_DESACTIVAR_CON_JEFES = (
    "No se puede desactivar un sector con usuarios activos asociados."
)
MSG_JEFES_EN_SECTOR_INACTIVO = (
    "No se pueden asociar usuarios activos a un sector inactivo."
)
MSG_ASIGNAR_EN_SECTOR_INACTIVO = (
    "No se pueden asignar Jefes de Servicio a un sector inactivo."
)
MSG_CONFLICTO = (
    "Otro usuario modificó los datos al mismo tiempo. Intentá de nuevo."
)
MSG_RETIRO_CON_USUARIOS_ACTIVOS = "No se puede desactivar el sector porque existen usuarios activos vinculados."
MSG_YA_INACTIVO = "El sector ya está inactivo y tiene información asociada, por lo que no puede eliminarse."
MSG_SECTOR_INEXISTENTE = "El sector no existe."
MSG_SECTOR_INACTIVO = (
    "El sector está inactivo y no puede utilizarse para nuevas operaciones."
)

# Acciones posibles al retirar de uso un sector.
RETIRO_ELIMINAR = "eliminar"
RETIRO_DESACTIVAR = "desactivar"


def crear_sector(nombre, descripcion, activo):
    """Crea un sector validando los datos y la unicidad del nombre.

    Args:
        nombre (str): Nombre del sector.
        descripcion (str): Descripción del sector.
        activo (str): "activo" o "inactivo".

    Returns:
        tuple[Sector | None, dict]: (sector, errores). Si la creación fue
        exitosa, `errores` está vacío; si no, `sector` es None y `errores`
        mapea cada campo con su mensaje.
    """
    datos, errores = validar_sector(nombre, descripcion, activo)
    if "nombre" not in errores and queries.get_sector_by_nombre(
        datos["nombre"]
    ):
        errores["nombre"] = MSG_NOMBRE_DUPLICADO
    if errores:
        return None, errores

    sector = Sector(**datos)
    db.session.add(sector)
    try:
        db.session.commit()
    except IntegrityError:
        # Otro request creó el mismo nombre entre la verificación y el commit.
        db.session.rollback()
        return None, {"nombre": MSG_NOMBRE_DUPLICADO}

    return sector, {}


def modificar_sector(sector, nombre, descripcion, activo, jefes_ids):
    """Modifica los datos y los responsables de un sector existente.

    Solo actualiza la fila del sector y sus asociaciones con Jefes de Servicio:
    los pedidos, autorizaciones y entregas referencian al sector por id, así
    que se conservan sin cambios.

    Las reglas sobre usuarios activos se evalúan sobre el estado resultante:
    se puede desactivar un sector si en el mismo envío se quitan sus jefes
    activos, pero no puede quedar inactivo con un jefe activo asociado.
    Tampoco se le pueden asignar jefes nuevos (activos o no) a un sector que
    queda inactivo; los que ya estaban asociados se conservan.

    Args:
        sector (Sector): Sector que se modifica.
        nombre (str): Nombre del sector.
        descripcion (str): Descripción del sector.
        activo (str): "activo" o "inactivo".
        jefes_ids (list[str]): Ids de los usuarios responsables del sector.

    Returns:
        tuple[Sector | None, dict]: (sector, errores), igual que `crear_sector`.
    """
    sector_id = sector.id
    datos, errores = validar_sector(nombre, descripcion, activo)
    ids, errores_jefes = validar_ids_jefes(jefes_ids)
    errores |= errores_jefes

    if "nombre" not in errores and queries.get_sector_by_nombre(
        datos["nombre"], excluir_id=sector_id
    ):
        errores["nombre"] = MSG_NOMBRE_DUPLICADO

    if "jefes" not in errores:
        jefes, error_jefes = _validar_jefes(ids, sector_id)
        if error_jefes:
            errores["jefes"] = error_jefes
        elif datos["activo"] is False and any(jefe.activo for jefe in jefes):
            if sector.activo:
                errores["activo"] = MSG_DESACTIVAR_CON_JEFES
            else:
                errores["jefes"] = MSG_JEFES_EN_SECTOR_INACTIVO
        elif datos["activo"] is False and _hay_jefes_nuevos(jefes, sector):
            errores["jefes"] = MSG_ASIGNAR_EN_SECTOR_INACTIVO

    if errores:
        return None, errores

    # Sin autoflush: cargar `sector.jefes` no debe enviar el UPDATE antes del commit,
    # así un IntegrityError solo puede surgir dentro del try.
    with db.session.no_autoflush:
        sector.nombre = datos["nombre"]
        sector.descripcion = datos["descripcion"]
        sector.activo = datos["activo"]
        sector.jefes = jefes
        # Se fija explícitamente porque `onupdate` no se dispara si solo cambian los jefes.
        sector.fecha_modificacion = func.now()
    try:
        db.session.commit()
    except IntegrityError:
        # Otro request tomó el nombre o alguno de los jefes antes del commit.
        db.session.rollback()
        if queries.get_sector_by_nombre(datos["nombre"], excluir_id=sector_id):
            return None, {"nombre": MSG_NOMBRE_DUPLICADO}
        return None, {"general": MSG_CONFLICTO}

    return sector, {}


def _hay_jefes_nuevos(jefes, sector):
    """Indica si en `jefes` hay usuarios que todavía no son responsables del sector.

    Los jefes ya asociados a un sector inactivo se conservan; solo se
    consideran nuevos los que se estarían agregando en esta modificación.

    Args:
        jefes (list[User]): Jefes elegidos para el sector.
        sector (Sector): Sector que se modifica, con sus jefes actuales.

    Returns:
        bool: True si al menos uno de los jefes elegidos es una asignación nueva.
    """
    actuales = {jefe.id for jefe in sector.jefes}
    return any(jefe.id not in actuales for jefe in jefes)


def _validar_jefes(ids, sector_id):
    """Verifica que los usuarios existan, sean Jefes de Servicio y estén libres.

    Args:
        ids (list[int]): Ids de los usuarios elegidos.
        sector_id (int): Sector al que se asignan.

    Returns:
        tuple[list[User], str | None]: (usuarios, mensaje de error o None).
    """
    usuarios = queries.get_users_by_ids(ids)
    if len(usuarios) != len(ids):
        return [], MSG_JEFE_INEXISTENTE

    mensajes = [
        f"{u.nombre} {u.apellido} no tiene rol {ROL_JEFE_SERVICIO}."
        for u in usuarios
        if u.rol.nombre != ROL_JEFE_SERVICIO
    ]
    mensajes += [
        f"{u.nombre} {u.apellido} ya es responsable del sector {s.nombre}."
        for u, s in queries.get_jefes_en_otro_sector(ids, sector_id)
    ]
    return usuarios, " ".join(mensajes) or None


def evaluar_retiro(sector):
    """Determina qué pasaría al retirar de uso un sector, sin modificar nada.

    - Con usuarios activos vinculados: no se puede retirar.
    - Sin usuarios, pedidos ni (a futuro) personal asociado: se elimina (baja lógica).
    - Con información asociada: se desactiva para conservar el historial.

    Args:
        sector (Sector): Sector a retirar.

    Returns:
        tuple[str | None, str | None]: (acción, error). La acción es
        RETIRO_ELIMINAR o RETIRO_DESACTIVAR; si no se puede retirar, la acción
        es None y `error` explica el motivo.
    """
    if queries.tiene_jefes_activos(sector.id):
        return None, MSG_RETIRO_CON_USUARIOS_ACTIVOS
    if not queries.tiene_asociaciones(sector.id):
        return RETIRO_ELIMINAR, None
    if not sector.activo:
        return None, MSG_YA_INACTIVO
    return RETIRO_DESACTIVAR, None


def retirar_sector(sector):
    """Elimina (baja lógica) o desactiva un sector según sus asociaciones.

    La baja lógica completa `fecha_eliminacion`; la desactivación pone el
    estado en Inactivo. En ningún caso se borran ni modifican los registros
    históricos asociados al sector.

    Args:
        sector (Sector): Sector a retirar.

    Returns:
        tuple[str | None, str | None]: (acción realizada, error), igual que
        `evaluar_retiro`.
    """
    accion, error = evaluar_retiro(sector)
    if error:
        return None, error

    if accion == RETIRO_ELIMINAR:
        sector.delete()
    else:
        sector.activo = False
        sector.fecha_modificacion = func.now()
    db.session.commit()
    return accion, None


def obtener_sector_utilizable(sector_id):
    """Obtiene un sector apto para nuevas asignaciones de personal, usuarios, pedidos o cupos.

    Los módulos que asocien algo nuevo a un sector deben usar esta función
    en lugar de buscar el sector directamente: un sector inactivo o
    eliminado no puede usarse para nuevas operaciones.

    Args:
        sector_id (int): Id del sector.

    Returns:
        tuple[Sector | None, str | None]: (sector, error). Si no existe o
        está inactivo, `sector` es None y `error` explica el motivo.
    """
    sector = queries.get_sector_by_id(sector_id)
    if sector is None:
        return None, MSG_SECTOR_INEXISTENTE
    if not sector.activo:
        return None, MSG_SECTOR_INACTIVO
    return sector, None


def obtener_listado_sectores(filtros):
    """Obtiene una página del listado de sectores con su información de paginación.

    Respeta el tamaño de página configurado. Si la página pedida supera
    la última, devuelve la última.

    Args:
        filtros (dict): Filtros normalizados por `validar_filtros_listado`
            (nombre, activo, jefe_id, orden, direccion, pagina).

    Returns:
        dict: sectores (list[Sector]), total (int), pagina (int),
        total_paginas (int) y por_pagina (int).
    """
    por_pagina = obtener_elementos_por_pagina()
    pagina = filtros["pagina"]
    criterios = {
        "nombre": filtros["nombre"],
        "activo": filtros["activo"],
        "jefe_id": filtros["jefe_id"],
        "orden": filtros["orden"],
        "direccion": filtros["direccion"],
        "por_pagina": por_pagina,
    }

    sectores, total = queries.listar_sectores(pagina=pagina, **criterios)
    total_paginas = max(1, -(-total // por_pagina))
    if pagina > total_paginas:
        pagina = total_paginas
        sectores, total = queries.listar_sectores(pagina=pagina, **criterios)

    return {
        "sectores": sectores,
        "total": total,
        "pagina": pagina,
        "total_paginas": total_paginas,
        "por_pagina": por_pagina,
    }


def obtener_sector(sector_id):
    """Obtiene un sector vigente, incluyendo los desactivados para históricos."""
    return queries.get_sector_by_id(sector_id)


def serializar_sector(sector):
    """Devuelve los datos públicos de un sector, sin usuarios ni credenciales."""
    return {
        "id": sector.id,
        "nombre": sector.nombre,
        "descripcion": sector.descripcion,
        "activo": sector.activo,
        "estado": "activo" if sector.activo else "inactivo",
        "fecha_creacion": sector.fecha_creacion.isoformat(),
        "fecha_modificacion": sector.fecha_modificacion.isoformat(),
    }
