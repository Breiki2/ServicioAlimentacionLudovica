import http from '@/api/http'

// Módulo de Carga de Pedidos (Jefe de Servicio). Rutas de la API de la Etapa 1;
// los cuerpos cambian con las Ampliaciones de la API de la Etapa 2.
type Parametros = Record<string, string | number | undefined>

export const listarPedidos = (params?: Parametros) => http.get('/requests', { params })
export const obtenerPedido = (id: number) => http.get(`/requests/${id}`)
export const crearPedido = (cuerpo: unknown) => http.post('/requests', cuerpo)
export const modificarPedido = (id: number, cuerpo: unknown) => http.put(`/requests/${id}`, cuerpo)
// Sin parámetros borra toda la programación; con { alcance: 'dia' }, solo ese pedido.
export const eliminarPedido = (id: number, params?: Parametros) => http.delete(`/requests/${id}`, { params })

export const listarPersonalDelSector = (sectorId: number) =>
  http.get(`/sectors/${sectorId}/personnel`)
export const buscarPersonal = (params?: Parametros) => http.get('/personnel', { params })
export const crearPersonal = (cuerpo: unknown) => http.post('/personnel', cuerpo)
export const modificarPersonal = (id: number, cuerpo: unknown) =>
  http.put(`/personnel/${id}`, cuerpo)
export const eliminarPersonal = (id: number) => http.delete(`/personnel/${id}`)

export const listarCupos = (params?: Parametros) => http.get('/quotas', { params })
export const listarTiposMenu = () => http.get('/menu-types')
export const listarTiposComida = () => http.get('/meal-types')
export const listarTiposPersonal = () => http.get('/personnel-types')
export const resumenPedidos = (params?: Parametros) => http.get('/summaries/requests', { params })
