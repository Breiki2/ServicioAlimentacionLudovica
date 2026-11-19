export type EstadoApi = 'activo' | 'mantenimiento' | 'fuera_de_servicio'

export async function consultarEstadoApi(): Promise<EstadoApi> {
  try {
    const respuesta = await fetch(`${import.meta.env.VITE_API_URL}/health`)
    if (!respuesta.ok) return 'fuera_de_servicio'
    const datos = await respuesta.json() as { estado?: string }
    return datos.estado === 'mantenimiento' ? 'mantenimiento' : 'activo'
  } catch {
    return 'fuera_de_servicio'
  }
}
