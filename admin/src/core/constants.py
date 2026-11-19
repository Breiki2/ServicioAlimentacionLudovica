"""Constantes globales del dominio."""

from zoneinfo import ZoneInfo

ZONA_HOSPITAL = ZoneInfo("America/Argentina/Buenos_Aires")

# Nombres de los roles tal como se guardan en la tabla `roles`.
ROL_ADMINISTRADOR = "Administrador"
ROL_JEFE_SERVICIO = "Jefe de Servicio"
ROL_SERVICIO_ALIMENTACION = "Servicio de Alimentación"
ROL_SECTOR_COMEDOR = "Sector Comedor"

ROLES_VALIDOS = {
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SERVICIO_ALIMENTACION,
    ROL_SECTOR_COMEDOR,
}

# Paginacion: valor por defecto si todavia no existe la fila de configuracion.
PAGE_SIZE_DEFAULT = 10

# Modo mantenimiento: valores por defecto si todavia no existe la fila de configuracion.
MAINTENANCE_MODE_DEFAULT = False
MAINTENANCE_MESSAGE_DEFAULT = ""

# Nombre del tipo de personal Residente tal como se guarda en la tabla `tipos_personal`.
TIPO_PERSONAL_RESIDENTE = "Residente"
