import http from '@/api/http'

export interface HorarioComida {
  inicio: string
  fin: string
}

export interface Configuracion {
  elementos_por_pagina: number
  hora_corte_pedidos: string
  horarios_comida: Record<'desayuno' | 'almuerzo' | 'merienda' | 'cena', HorarioComida>
  modo_mantenimiento: boolean
  mensaje_mantenimiento: string
}

export async function obtenerConfiguracion(): Promise<Configuracion> {
  const { data } = await http.get<Configuracion>('/configuration')
  return data
}
