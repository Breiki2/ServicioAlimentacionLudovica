import http from '@/api/http'
import type { ResumenIndicadores } from '../datosGraficos'

// Reportes y Estadísticas (Servicio de Alimentación). Los totales se calculan en la API.
type Parametros = Record<string, string | number | undefined>
export type TipoResumen = 'requests' | 'authorizations' | 'deliveries'

export const obtenerResumen = (tipo: TipoResumen, params?: Parametros) =>
  http.get(`/summaries/${tipo}`, { params })
export const resumenEntregasDelDia = (params?: Parametros) =>
  http.get('/deliveries/summary', { params })
export const listarSectores = (params?: Parametros) => http.get('/sectors', { params })
export const listarTiposMenu = () => http.get('/menu-types')
export const obtenerReporte = (params: Parametros) => http.get('/summaries/reports', { params })
export const exportarReporte = (params: Parametros) =>
  http.get('/summaries/reports', { params: { ...params, formato: 'csv' }, responseType: 'blob' })
export const obtenerIndicadores = (params: Parametros) => http.get<ResumenIndicadores>('/summaries/indicators', { params })
export const exportarIndicadores = (params: Parametros) =>
  http.get('/summaries/indicators', { params: { ...params, formato: 'csv' }, responseType: 'blob' })
