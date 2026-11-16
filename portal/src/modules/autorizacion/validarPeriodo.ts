export function validarPeriodo(desde: string, hasta: string, hoy: string): string {
  if (!desde || !hasta) return 'Indicá la fecha inicial y la fecha final.'
  if (desde < hoy || hasta < hoy) return 'Las fechas no pueden ser anteriores a hoy.'
  if (hasta < desde) return 'La fecha final no puede ser anterior a la inicial.'
  return ''
}
