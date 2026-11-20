import http from '@/api/http'

// Módulo de Entrega (Sector Comedor, modo kiosco).
type Parametros = Record<string, string | number | undefined>

export const buscarComidasAutorizadas = (params?: Parametros) =>
  http.get('/authorized-meals', { params })
export const buscarComidasKiosco = (params?: Parametros) =>
  http.get('/kiosk-meals', { params })
export const comidasDePersona = (personaId: number, params?: Parametros) =>
  http.get(`/authorized-meals/${personaId}`, { params })

export const registrarEntrega = (cuerpo: unknown) => http.post('/deliveries', cuerpo)
export const listarEntregas = (params?: Parametros) => http.get('/deliveries', { params })
export const obtenerEntrega = (id: number) => http.get(`/deliveries/${id}`)
export const resumenEntregas = (params?: Parametros) =>
  http.get('/deliveries/summary', { params })
export const listarSectores = (params?: Parametros) => http.get('/sectors', { params })
export const listarTiposComida = () => http.get('/meal-types')
