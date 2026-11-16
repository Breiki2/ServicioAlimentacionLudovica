import assert from 'node:assert/strict'
import { validarPeriodo } from './validarPeriodo.ts'

assert.equal(validarPeriodo('2026-11-16', '2026-11-16', '2026-11-16'), '')
assert.equal(validarPeriodo('2026-11-16', '2026-11-20', '2026-11-16'), '')
assert.ok(validarPeriodo('', '2026-11-20', '2026-11-16'))
assert.ok(validarPeriodo('2026-11-15', '2026-11-20', '2026-11-16'))
assert.ok(validarPeriodo('2026-11-20', '2026-11-19', '2026-11-16'))
