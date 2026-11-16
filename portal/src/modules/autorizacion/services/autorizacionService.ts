import http from '@/api/http'

// Módulo de Autorización (Servicio de Alimentación).
type Parametros = Record<string, string | number | undefined>

export const listarPedidos = (params?: Parametros) => http.get('/authorizations', { params })
export const listarFechasConPedidos = (params: Parametros) =>
  http.get('/authorization-dates', { params })
export const exportarAutorizaciones = (detalle: boolean, params: Parametros) =>
  http.get(detalle ? '/authorized-meals' : '/summaries/authorizations', { params: { ...params, ...(detalle ? {} : { agrupamiento: 'sector_comida_menu' }), formato: 'csv' }, responseType: 'blob' })
export const obtenerPedido = (id: number) => http.get(`/authorizations/${id}`)
export const autorizarPedido = (id: number, cuerpo: unknown) =>
  http.put(`/authorizations/${id}`, cuerpo)
export const rechazarPedido = (id: number, cuerpo: unknown) =>
  http.post(`/authorizations/${id}/reject`, cuerpo)

export const listarCupos = (params?: Parametros) => http.get('/quotas', { params })
export const crearCupo = (cuerpo: unknown) => http.post('/quotas', cuerpo)
export const modificarCupo = (id: number, cuerpo: unknown) => http.put(`/quotas/${id}`, cuerpo)

export const listarSectores = (params?: Parametros) => http.get('/sectors', { params })
/** Todos los sectores, activos e inactivos, recorriendo las páginas de la API. */
export async function listarTodosLosSectores(): Promise<{ id: number; nombre: string; activo: boolean }[]> {
  const primera = await listarSectores({ estado: 'todos', page: 1 })
  const todos = [...primera.data.sectores]
  for (let page = 2; page <= primera.data.total_paginas; page++) {
    todos.push(...(await listarSectores({ estado: 'todos', page })).data.sectores)
  }
  return todos
}
export const listarTiposComida = () => http.get('/meal-types')
export const listarTiposPersonal = () => http.get('/personnel-types')
export const listarPersonal = (params?: Parametros) => http.get('/personnel', { params })
export const generarAlmuerzosResidentes = (cuerpo: { fecha_inicio: string; fecha_fin: string; excluidos: number[] }) => http.post('/resident-lunches', cuerpo)
export const listarTiposMenu = () => http.get('/menu-types')
export const resumenAutorizaciones = (params?: Parametros) =>
  http.get('/summaries/authorizations', { params })
