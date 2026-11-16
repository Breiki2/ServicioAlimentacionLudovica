import assert from 'node:assert/strict'
import { diasDelCalendario, formatearFecha, lunesDe, periodoVecino, rangoDeVista } from './periodos.ts'

assert.equal(formatearFecha('2026-11-05'), '05/11/2026')
assert.equal(lunesDe('2026-11-16'), '2026-11-16') // lunes
assert.equal(lunesDe('2026-11-22'), '2026-11-16') // domingo
assert.deepEqual(rangoDeVista('semanal', '2026-12-31'), { desde: '2026-12-28', hasta: '2027-01-03' })
assert.deepEqual(rangoDeVista('diaria', '2026-11-16'), { desde: '2026-11-16', hasta: '2026-11-16' })

const dias = diasDelCalendario('2026-11-16')
assert.equal(dias.length, 42)
assert.equal(dias[0].fecha, '2026-10-26')
assert.equal(dias.filter((dia) => dia.delMes).length, 30)

const conDatos = ['2026-11-10', '2026-11-16', '2026-11-18', '2026-11-30']
assert.equal(periodoVecino(conDatos, 'diaria', '2026-11-16', 1), '2026-11-18')
assert.equal(periodoVecino(conDatos, 'diaria', '2026-11-16', -1), '2026-11-10')
assert.equal(periodoVecino(conDatos, 'diaria', '2026-11-12', 1), '2026-11-16') // salta días sin datos
// En la vista semanal se salta a la semana siguiente con datos, no al día siguiente.
assert.equal(periodoVecino(conDatos, 'semanal', '2026-11-16', 1), '2026-11-30')
assert.equal(periodoVecino(conDatos, 'semanal', '2026-11-16', -1), '2026-11-10')
assert.equal(periodoVecino(conDatos, 'diaria', '2026-11-30', 1), null)
