// Fechas como texto ISO (AAAA-MM-DD), operadas en UTC para no depender de la zona horaria.
export type Vista = 'diaria' | 'semanal'

const DIA_MS = 86_400_000

function aFecha(iso: string): Date {
  return new Date(`${iso}T00:00:00Z`)
}

function aIso(fecha: Date): string {
  return fecha.toISOString().slice(0, 10)
}

export function sumarDias(iso: string, dias: number): string {
  return aIso(new Date(aFecha(iso).getTime() + dias * DIA_MS))
}

/** Lunes de la semana de la fecha (semana de lunes a domingo, como la API). */
export function lunesDe(iso: string): string {
  return sumarDias(iso, -((aFecha(iso).getUTCDay() + 6) % 7))
}

export function formatearFecha(iso: string): string {
  const [anio, mes, dia] = iso.split('-')
  return `${dia}/${mes}/${anio}`
}

export function rangoDeVista(vista: Vista, fecha: string): { desde: string; hasta: string } {
  if (vista === 'diaria') return { desde: fecha, hasta: fecha }
  const desde = lunesDe(fecha)
  return { desde, hasta: sumarDias(desde, 6) }
}

/** 42 días (6 semanas desde el lunes) que muestra el calendario del mes de la fecha. */
export function diasDelCalendario(fecha: string): { fecha: string; delMes: boolean }[] {
  const primero = `${fecha.slice(0, 8)}01`
  const inicio = lunesDe(primero)
  return Array.from({ length: 42 }, (_, indice) => {
    const dia = sumarDias(inicio, indice)
    return { fecha: dia, delMes: dia.slice(0, 7) === fecha.slice(0, 7) }
  })
}

export function sumarMeses(fecha: string, meses: number): string {
  const actual = aFecha(`${fecha.slice(0, 8)}01`)
  actual.setUTCMonth(actual.getUTCMonth() + meses)
  return aIso(actual)
}

/**
 * Próxima (direccion 1) o anterior (-1) fecha con datos fuera del período actual.
 * `conDatos` debe estar ordenada. Devuelve null si no hay otro período con pedidos.
 */
export function periodoVecino(
  conDatos: string[],
  vista: Vista,
  fecha: string,
  direccion: 1 | -1,
): string | null {
  const { desde, hasta } = rangoDeVista(vista, fecha)
  if (direccion === 1) return conDatos.find((dia) => dia > hasta) ?? null
  return [...conDatos].reverse().find((dia) => dia < desde) ?? null
}
