export interface FilaGrafico { etiqueta: string; pedidas: number; autorizadas: number; entregadas: number }
export interface Indicadores {
  pedidas: number
  regulares: number
  excepciones: number
  sin_condicion: number
  autorizadas: number
  entregadas: number
  diferencia_pedidas_autorizadas: number
  diferencia_autorizadas_entregadas: number
}
export interface ResumenIndicadores extends Indicadores {
  grupos: (Indicadores & { grupo: number | string | (number | string)[]; etiqueta: string })[]
}
export interface Resumen {
  pedidas?: number
  autorizadas: number
  entregadas?: number
  grupos: { grupo: string | number; pedidas?: number; autorizadas: number; entregadas?: number }[]
}

// Une agregados del servidor sin calcular totales desde listados paginados.
export function unirGrupos(pedidos: Resumen, entregas: Resumen, etiqueta: (grupo: string | number) => string): FilaGrafico[] {
  const grupos = new Map(entregas.grupos.map((fila) => [fila.grupo, fila]))
  return pedidos.grupos.map((fila) => ({
    etiqueta: etiqueta(fila.grupo), pedidas: fila.pedidas ?? 0,
    autorizadas: fila.autorizadas, entregadas: grupos.get(fila.grupo)?.entregadas ?? 0,
  }))
}

export function hayDatos(filas: FilaGrafico[]): boolean {
  return filas.some((fila) => fila.pedidas > 0 || fila.autorizadas > 0 || fila.entregadas > 0)
}
