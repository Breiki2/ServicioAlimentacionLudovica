"""Constantes globales del dominio."""

# Nombres de los roles tal como se guardan en la tabla `roles`.
ROL_ADMINISTRADOR = "Administrador"
ROL_JEFE_SERVICIO = "Jefe de Servicio"
ROL_SERVICIO_ALIMENTACION = "Servicio de Alimentación"
ROL_SECTOR_COMEDOR = "Sector Comedor"

ROLES_VALIDOS = {
    ROL_ADMINISTRADOR,  
    ROL_JEFE_SERVICIO,
    ROL_SERVICIO_ALIMENTACION,
    ROL_SECTOR_COMEDOR
}

# Paginación: máximo de registros por página.
# Se usa como fallback hasta que exista el módulo de Ajustes con valor configurable.
PAGE_SIZE_DEFAULT = 25

# Nombre del tipo de personal Residente tal como se guarda en la tabla `tipos_personal`.
TIPO_PERSONAL_RESIDENTE = "Residente"
