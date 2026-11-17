import assert from 'node:assert/strict'
import { hayDatos, unirGrupos } from './datosGraficos.ts'
const pedidos = { autorizadas: 7, grupos: [{ grupo: 1, pedidas: 10, autorizadas: 7 }, { grupo: 2, pedidas: 3, autorizadas: 0 }] }
const entregas = { autorizadas: 7, grupos: [{ grupo: 2, autorizadas: 0, entregadas: 0 }, { grupo: 1, autorizadas: 7, entregadas: 5 }] }
const filas = unirGrupos(pedidos, entregas, (id) => `Sector ${id}`)
assert.deepEqual(filas, [
  { etiqueta: 'Sector 1', pedidas: 10, autorizadas: 7, entregadas: 5 },
  { etiqueta: 'Sector 2', pedidas: 3, autorizadas: 0, entregadas: 0 },
])
assert.equal(hayDatos(filas), true)
assert.equal(hayDatos([]), false)
assert.equal(hayDatos([{ etiqueta: 'Total', pedidas: 0, autorizadas: 0, entregadas: 0 }]), false)
assert.equal(unirGrupos(pedidos, { autorizadas: 0, grupos: [] }, String)[0].entregadas, 0)
