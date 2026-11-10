// Deben coincidir con admin/src/core/constants.py (roles.nombre en la base).
export const ROL_JEFE_SERVICIO = 'Jefe de Servicio'
export const ROL_SERVICIO_ALIMENTACION = 'Servicio de Alimentación'
export const ROL_SECTOR_COMEDOR = 'Sector Comedor'

export type Rol =
  | typeof ROL_JEFE_SERVICIO
  | typeof ROL_SERVICIO_ALIMENTACION
  | typeof ROL_SECTOR_COMEDOR

export const ROLES_OPERATIVOS: Rol[] = [
  ROL_JEFE_SERVICIO,
  ROL_SERVICIO_ALIMENTACION,
  ROL_SECTOR_COMEDOR,
]

/** Ruta inicial de cada rol (enunciado, "Login y manejo de sesión"). */
export const RUTA_INICIAL: Record<Rol, string> = {
  [ROL_JEFE_SERVICIO]: '/pedidos',
  [ROL_SERVICIO_ALIMENTACION]: '/autorizacion',
  [ROL_SECTOR_COMEDOR]: '/kiosco',
}
