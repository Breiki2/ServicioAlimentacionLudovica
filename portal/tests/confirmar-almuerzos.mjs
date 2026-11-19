// Requiere Playwright y el portal en ejecución. Las respuestas de la API se simulan.
import assert from 'node:assert/strict'
import { chromium } from 'playwright'

const urlPortal = process.env.TEST_PORTAL_URL ?? 'http://127.0.0.1:5174'
const browser = await chromium.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
})
try {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } })
  const hoy = new Date().toLocaleDateString('sv', { timeZone: 'America/Argentina/Buenos_Aires' })
  const solicitudes = []
  let responder
  const respuestaPendiente = new Promise((resolve) => { responder = resolve })
  await page.addInitScript(() => localStorage.setItem('ludovica.token', 'prueba'))
  await page.route((url) => url.pathname.startsWith('/api/'), async (route) => {
    const ruta = new URL(route.request().url()).pathname
    if (ruta === '/api/configuration') return route.fulfill({ json: { modo_mantenimiento: false } })
    if (ruta === '/api/auth/me') {
      return route.fulfill({ json: { id: 1, nombre: 'Ana', apellido: 'Prueba', rol: 'Servicio de Alimentación' } })
    }
    if (ruta === '/api/personnel-types') return route.fulfill({ json: [{ id: 1, nombre: 'Residente' }] })
    if (ruta === '/api/personnel') {
      return route.fulfill({ json: {
        personnel: [
          { id: 1, nombre: 'Ana', apellido: 'Paz', dni: 30111222 },
          { id: 2, nombre: 'Luis', apellido: 'Gil', dni: 30333444 },
        ],
        paginacion: { total_paginas: 1 },
      } })
    }
    assert.equal(ruta, '/api/resident-lunches')
    assert.equal(route.request().method(), 'POST')
    solicitudes.push(route.request().postDataJSON())
    await respuestaPendiente
    return route.fulfill({ status: 201, json: {
      generados: 1,
      omitidos: [{ person_id: 2, nombre: 'Luis', apellido: 'Gil', fecha: hoy, motivo: 'Excluido por el usuario.' }],
    } })
  })

  await page.goto(`${urlPortal}/autorizacion/residentes`)
  const lista = page.getByRole('region', { name: 'Residentes activos' }).locator('ul.lista')
  await lista.waitFor()
  for (const [width, columnas] of [[1440, 2], [900, 1], [390, 1]]) {
    await page.setViewportSize({ width, height: 844 })
    assert.equal(await lista.evaluate((elemento) => getComputedStyle(elemento).gridTemplateColumns.split(' ').length), columnas)
  }
  await page.getByRole('button', { name: 'Excluir a Luis Gil' }).click()
  for (const id of ['desde', 'hasta']) {
    await page.locator(`#${id}`).click()
    await page.locator(`[data-slot="calendar-cell-trigger"][data-value="${hoy}"]`).click()
  }
  await page.getByRole('button', { name: 'Revisar selección' }).click()
  await page.setViewportSize({ width: 1440, height: 844 })
  await page.getByText('Ver residentes incluidos', { exact: true }).click()
  const incluidos = page.getByRole('region', { name: 'Revisión de la selección' }).getByRole('list')
  assert.equal(await incluidos.evaluate((elemento) => getComputedStyle(elemento).gridTemplateColumns.split(' ').length), 2)
  await page.setViewportSize({ width: 390, height: 844 })
  const abrir = page.getByRole('button', { name: 'Autorizar almuerzos' })
  const modal = page.getByRole('alertdialog', { name: '¿Confirmar la autorización de almuerzos?' })
  await abrir.click()
  await modal.getByText('Residentes incluidos').waitFor()
  assert.deepEqual(await modal.locator('dd').allTextContents(), ['1', '1'])
  assert.equal(solicitudes.length, 0)
  await modal.getByRole('button', { name: 'Volver a revisar' }).click()
  await modal.waitFor({ state: 'hidden' })
  assert.equal(solicitudes.length, 0)
  assert.equal(await abrir.evaluate((elemento) => elemento === document.activeElement), true)

  await abrir.click()
  await modal.getByRole('button', { name: 'Confirmar autorización' }).click()
  await page.getByRole('button', { name: 'Generando…' }).waitFor()
  assert.equal(await page.getByRole('button', { name: 'Generando…' }).isDisabled(), true)
  responder()
  await page.getByRole('region', { name: 'Resultado de la autorización' }).waitFor()
  assert.deepEqual(solicitudes, [{ fecha_inicio: hoy, fecha_fin: hoy, excluidos: [2] }])
  await page.getByText('Ver almuerzos omitidos').click()
  await page.getByText('Excluido por el usuario.').waitFor()
  await page.locator('.toast').getByText('Almuerzos generados: 1.').waitFor()
  console.log('Almuerzos: el modal confirma una sola vez y permite volver sin guardar.')
} finally {
  await browser.close()
}
