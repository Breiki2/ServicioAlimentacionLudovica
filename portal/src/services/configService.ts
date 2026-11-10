import http from '@/api/http'

// shortcut: solo los campos que la API devuelve hoy; sumar horarios de comidas y
// hora de corte cuando GET /api/configuration los incluya (Ampliaciones de la API).
export interface Configuracion {
  elementos_por_pagina: number
  modo_mantenimiento: boolean
  mensaje_mantenimiento: string
}

export async function obtenerConfiguracion(): Promise<Configuracion> {
  const { data } = await http.get<Configuracion>('/configuration')
  return data
}
