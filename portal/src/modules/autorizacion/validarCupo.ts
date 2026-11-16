export function validarCupo(sector: string, comida: string, cantidad: string | number, sectores: number[], comidas: number[]) {
  const errores: Record<string, string> = {}
  if (!sectores.includes(Number(sector))) errores.sector = 'Seleccioná un sector activo.'
  if (!comidas.includes(Number(comida))) errores.comida = 'Seleccioná una comida.'
  const numero = Number(cantidad)
  if (!Number.isSafeInteger(numero) || numero <= 0) errores.cantidad = 'Ingresá un número entero mayor que cero.'
  return errores
}
