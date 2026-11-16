import assert from 'node:assert/strict'
import { validarCupo } from './validarCupo.ts'

assert.deepEqual(validarCupo('1', '2', '25', [1], [2]), {})
for (const cantidad of ['', 0, -1, 1.5, 'abc']) {
  assert.ok(validarCupo('1', '2', cantidad, [1], [2]).cantidad)
}
assert.ok(validarCupo('3', '2', 1, [1], [2]).sector)
assert.ok(validarCupo('1', '3', 1, [1], [2]).comida)
// Al editar, se conserva el sector original aunque ya esté inactivo.
assert.deepEqual(validarCupo('3', '2', '10', [3], [2]), {})
