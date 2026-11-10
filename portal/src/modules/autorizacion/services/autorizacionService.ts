import http from '@/api/http'

// Módulo de Autorización (Servicio de Alimentación).
type Parametros = Record<string, string | number | undefined>

export const listarPedidos = (params?: Parametros) => http.get('/authorizations', { params })
export const obtenerPedido = (id: number) => http.get(`/authorizations/${id}`)
export const autorizarPedido = (id: number, cuerpo: unknown) =>
  http.put(`/authorizations/${id}`, cuerpo)
export const rechazarPedido = (id: number, cuerpo: unknown) =>
  http.post(`/authorizations/${id}/reject`, cuerpo)

export const listarCupos = (params?: Parametros) => http.get('/quotas', { params })
export const crearCupo = (cuerpo: unknown) => http.post('/quotas', cuerpo)
export const modificarCupo = (id: number, cuerpo: unknown) => http.put(`/quotas/${id}`, cuerpo)

export const listarSectores = (params?: Parametros) => http.get('/sectors', { params })
export const listarTiposMenu = () => http.get('/menu-types')
export const resumenAutorizaciones = (params?: Parametros) =>
  http.get('/summaries/authorizations', { params })
