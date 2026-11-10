import http from '@/api/http'

// Reportes y Estadísticas (Servicio de Alimentación). Los totales se calculan en la API.
type Parametros = Record<string, string | number | undefined>
export type TipoResumen = 'requests' | 'authorizations' | 'deliveries'

export const obtenerResumen = (tipo: TipoResumen, params?: Parametros) =>
  http.get(`/summaries/${tipo}`, { params })
export const resumenEntregasDelDia = (params?: Parametros) =>
  http.get('/deliveries/summary', { params })
export const listarSectores = (params?: Parametros) => http.get('/sectors', { params })
export const listarTiposMenu = () => http.get('/menu-types')
