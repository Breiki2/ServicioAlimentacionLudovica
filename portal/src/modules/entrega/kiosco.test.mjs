import assert from 'node:assert/strict'
import {
  HORARIOS_POR_DEFECTO,
  calcularTurnoPorHora,
  fechaServicioISO,
  formatearErroresConflicto,
  normalizarClaveComida,
  sanearDni,
  sanearNombre,
  sanearBusqueda,
  validarDniKiosco,
  validarTerceroResponsable,
} from './kiosco.ts'

// Cálculo de turno por horario continuo (incluyendo cruce de medianoche en Cena).
assert.equal(calcularTurnoPorHora(HORARIOS_POR_DEFECTO, '06:00'), 'desayuno')
assert.equal(calcularTurnoPorHora(HORARIOS_POR_DEFECTO, '10:59'), 'desayuno')
assert.equal(calcularTurnoPorHora(HORARIOS_POR_DEFECTO, '11:00'), 'almuerzo')
assert.equal(calcularTurnoPorHora(HORARIOS_POR_DEFECTO, '15:00'), 'merienda')
assert.equal(calcularTurnoPorHora(HORARIOS_POR_DEFECTO, '19:00'), 'cena')
assert.equal(calcularTurnoPorHora(HORARIOS_POR_DEFECTO, '23:45'), 'cena')
assert.equal(calcularTurnoPorHora(HORARIOS_POR_DEFECTO, '02:30'), 'cena')
assert.equal(calcularTurnoPorHora(HORARIOS_POR_DEFECTO, '05:59'), 'cena')

// Fecha de jornada del servicio: cambia al día siguiente al comenzar el desayuno.
assert.equal(fechaServicioISO(HORARIOS_POR_DEFECTO, new Date(2026, 10, 17, 23, 59)), '2026-11-17')
assert.equal(fechaServicioISO(HORARIOS_POR_DEFECTO, new Date(2026, 10, 18, 0, 0)), '2026-11-17')
assert.equal(fechaServicioISO(HORARIOS_POR_DEFECTO, new Date(2026, 10, 18, 5, 59)), '2026-11-17')
assert.equal(fechaServicioISO(HORARIOS_POR_DEFECTO, new Date(2026, 10, 18, 6, 0)), '2026-11-18')

// Resguardo ante configuraciones con hueco: mantiene el turno anterior.
const conHuecos = {
  desayuno: { inicio: '07:00', fin: '09:00' },
  almuerzo: { inicio: '12:00', fin: '14:00' },
  merienda: { inicio: '16:00', fin: '18:00' },
  cena: { inicio: '20:00', fin: '22:00' },
}
assert.equal(calcularTurnoPorHora(conHuecos, '10:30'), 'desayuno')
assert.equal(calcularTurnoPorHora(conHuecos, '15:00'), 'almuerzo')
assert.equal(calcularTurnoPorHora(conHuecos, '05:00'), 'cena')

// Validación de DNI al escribir y al buscar.
assert.equal(validarDniKiosco('', false), '')
assert.notEqual(validarDniKiosco('', true), '')
assert.equal(validarDniKiosco('3000', false), '')
assert.notEqual(validarDniKiosco('3000', true), '')
assert.notEqual(validarDniKiosco('30abc', false), '')
assert.notEqual(validarDniKiosco('01234567', false), '')
assert.equal(validarDniKiosco('123456789', true), '')
assert.notEqual(validarDniKiosco('1234567890', false), '')
assert.equal(validarDniKiosco('3000001', true), '')
assert.equal(validarDniKiosco('30000001', true), '')

// Validación de tercero responsable.
assert.equal(validarTerceroResponsable({ dni: '30111222', nombre: 'Ana', apellido: 'Paz' }).valido, true)
assert.equal(validarTerceroResponsable({ dni: '123', nombre: '', apellido: 'Paz' }).valido, false)

// Saneamiento de las entradas de búsqueda del kiosco.
assert.equal(sanearDni(' 30 000-001 '), '30000001')
assert.equal(sanearDni('30abc01'), '3001')
assert.equal(sanearDni('abc'), '')
assert.equal(sanearNombre('María2  José'), 'María José')
assert.equal(sanearNombre('¡López! 😀'), 'López ')
assert.equal(sanearBusqueda('Pérez 30 <b>'), 'Pérez 30 b')

// Normalización de nombre de comida.
assert.equal(normalizarClaveComida(' Almuerzo '), 'almuerzo')
assert.equal(normalizarClaveComida('Otro'), null)

// Formateo de conflictos 409 identificando persona y comida.
const conflictos = formatearErroresConflicto(
  { persona_5_comida_2: 'La comida ya fue entregada.' },
  new Map([[5, { id: 5, dni: 30000001, nombre: 'Mariana', apellido: 'López' }]]),
  new Map([[2, 'Almuerzo']]),
)
assert.equal(conflictos.length, 1)
assert.match(conflictos[0], /López, Mariana/)
assert.match(conflictos[0], /Almuerzo/)
