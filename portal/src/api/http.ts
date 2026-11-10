import axios, { AxiosError } from 'axios'

/** Error de la API normalizado para toda la app. */
export interface ApiError {
  status: number | null // null = error de red
  mensaje: string
  errores: Record<string, unknown> | null // detalle por campo (400) o del conflicto (409)
}

interface Manejadores {
  obtenerToken: () => string | null
  noAutorizado: () => void
  mantenimiento: (mensaje: string) => void
  avisar: (error: ApiError) => void
}

// Se registran desde main.ts para no acoplar este módulo al router ni a los stores.
let manejadores: Manejadores | null = null

export function configurarHttp(nuevos: Manejadores): void {
  manejadores = nuevos
}

const http = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  headers: { 'Content-Type': 'application/json' },
})

http.interceptors.request.use((config) => {
  const token = manejadores?.obtenerToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

http.interceptors.response.use(
  (respuesta) => respuesta,
  (
    error: AxiosError<{
      error?: string
      description?: string
      errores?: Record<string, unknown>
      mensaje?: string // 503: mensaje configurado por el Administrador
    }>,
  ) => {
    const status = error.response?.status ?? null
    const datos = error.response?.data
    const apiError: ApiError = {
      status,
      mensaje: datos?.description ?? datos?.error ?? mensajePorDefecto(status),
      errores: datos?.errores ?? null,
    }

    if (status === 401) {
      manejadores?.noAutorizado()
    } else if (status === 503) {
      manejadores?.mantenimiento(datos?.mensaje || apiError.mensaje)
    } else if (status !== 400 && status !== 409) {
      // 400 y 409 los resuelve cada vista: errores por campo o recarga de datos.
      manejadores?.avisar(apiError)
    }
    return Promise.reject(apiError)
  },
)

function mensajePorDefecto(status: number | null): string {
  switch (status) {
    case null:
      return 'No se pudo conectar con el servidor. Revisá la conexión e intentá de nuevo.'
    case 401:
      return 'Tu sesión expiró. Volvé a iniciar sesión.'
    case 403:
      return 'No tenés permisos para realizar esta operación.'
    case 404:
      return 'El recurso no existe o fue eliminado.'
    case 409:
      return 'La operación entra en conflicto con el estado actual de los datos.'
    case 503:
      return 'El sistema está en mantenimiento.'
    default:
      return 'Ocurrió un error inesperado. Intentá de nuevo.'
  }
}

export default http
