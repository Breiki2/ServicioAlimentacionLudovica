// Requiere Playwright y el portal en http://127.0.0.1:5174; la API se simula.
import { chromium } from 'playwright'
import assert from 'node:assert/strict'

const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' })
try {
  const page = await browser.newPage()
  const errores = []
  page.on('pageerror', (error) => errores.push(error.message))
  let vacio = false
  let fallo = false
  let peticiones = []
  let moduloChart
  page.on('request', (request) => {
    if (/\/deps\/chart.*auto.*\.js/.test(request.url())) moduloChart = request.url()
  })
  await page.addInitScript(() => localStorage.setItem('ludovica.token', 'prueba'))
  await page.route('http://localhost:5000/api/**', async (route) => {
    const url = new URL(route.request().url())
    const path = url.pathname
    let data
    if (path.endsWith('/configuration')) data = { modo_mantenimiento: false, elementos_por_pagina: 10 }
    else if (path.endsWith('/auth/me')) data = { id: 1, nombre: 'Ana', apellido: 'Prueba', rol: 'Servicio de Alimentación', sector: null }
    else if (path.endsWith('/sectors')) data = { sectores: [{ id: 1, nombre: 'Guardia' }, { id: 2, nombre: 'Residentes' }], total_paginas: 1 }
    else if (path.endsWith('/meal-types')) data = [{ id: 1, nombre: 'Almuerzo' }]
    else if (path.endsWith('/menu-types')) data = [{ id: 1, nombre: 'General' }, { id: 2, nombre: 'Celíaco' }]
    else if (path.includes('/summaries/')) {
      peticiones.push(url)
      if (fallo) return route.fulfill({ status: 500, json: { error: 'Error de prueba' } })
      const entrega = path.endsWith('/deliveries')
      const agrupamiento = url.searchParams.get('agrupamiento')
      const grupos = ['sector', 'tipo_menu'].includes(agrupamiento) ? [1, 2] : ['2026-11-01', '2026-11-02']
      data = vacio ? { pedidas: 0, autorizadas: 0, entregadas: 0, grupos: [] } : {
        ...(entrega ? { autorizadas: 8, entregadas: 5 } : { pedidas: 12, autorizadas: 8 }),
        grupos: grupos.map((grupo, i) => ({ grupo, ...(entrega ? { autorizadas: 4, entregadas: i ? 2 : 3 } : { pedidas: i ? 5 : 7, autorizadas: 4 }) })),
      }
      if (!vacio && url.searchParams.has('sector_id')) {
        const grupo = agrupamiento === 'sector' || agrupamiento === 'tipo_menu' ? 2 : '2026-11-01'
        data = {
          ...(entrega ? { autorizadas: 4, entregadas: 3 } : { pedidas: 7, autorizadas: 4 }),
          grupos: [{ grupo, ...(entrega ? { autorizadas: 4, entregadas: 3 } : { pedidas: 7, autorizadas: 4 }) }],
        }
      }
    } else return route.abort()
    return route.fulfill({ json: data })
  })
  await page.goto('http://127.0.0.1:5174/reportes')
  await page.locator('canvas').nth(3).waitFor()
  assert.equal(await page.locator('canvas').count(), 4)
  const dona = await page.evaluate(async (url) => {
    const { default: Chart } = await import(url)
    const grafico = Chart.getChart(document.querySelector('canvas'))
    return { tipo: grafico.config.type, etiquetas: grafico.data.labels, valores: grafico.data.datasets[0].data }
  }, moduloChart)
  assert.deepEqual(dona, { tipo: 'doughnut', etiquetas: ['Pedidas', 'Autorizadas', 'Entregadas'], valores: [12, 8, 5] })
  const desdeInicial = await page.getByLabel('Desde', { exact: true }).inputValue()
  const hastaInicial = await page.getByLabel('Hasta', { exact: true }).inputValue()
  await page.locator('summary').first().click()
  assert.deepEqual(await page.locator('table').first().locator('tbody td').allTextContents(), ['Total del período', '12', '8', '5'])
  await page.getByText('Ver tabla de datos: distribución por sector', { exact: true }).click()
  assert.deepEqual(await page.locator('table').nth(2).locator('tbody td').allTextContents(), ['Guardia', '7', '4', '3', 'Residentes', '5', '4', '2'])
  await page.getByText('Ver tabla de datos: evolución temporal', { exact: true }).click()
  assert.deepEqual(await page.locator('table').nth(1).locator('tbody td').allTextContents(), ['01/11/2026', '7', '4', '3', '02/11/2026', '5', '4', '2'])
  await page.getByText('Ver tabla de datos: distribución por tipo de menú', { exact: true }).click()
  assert.deepEqual(await page.locator('table').nth(3).locator('tbody td').allTextContents(), ['General', '7', '4', '3', 'Celíaco', '5', '4', '2'])
  for (const width of [390, 900, 1440]) {
    await page.setViewportSize({ width, height: 1000 })
    await page.waitForTimeout(150)
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), `Desborde a ${width}px`)
    for (const canvas of await page.locator('canvas').all()) {
      assert.ok(await canvas.evaluate((el) => el.width > 0 && el.height > 0))
    }
    await page.screenshot({ path: `${process.env.TEMP}/reportes-${width}.png`, fullPage: true })
  }
  peticiones = []
  const canvasInicial = await page.locator('canvas').first().elementHandle()
  await page.getByLabel('Sector', { exact: true }).selectOption('2')
  await page.getByLabel('Comida', { exact: true }).selectOption('1')
  await page.getByLabel('Tipo de menú', { exact: true }).selectOption('2')
  await page.getByLabel('Evolución agrupada por').selectOption('semana')
  assert.equal(await page.locator('canvas').count(), 4)
  assert.ok(await canvasInicial.evaluate((canvas) => canvas.isConnected))
  assert.equal(peticiones.length, 0)
  await page.getByText('Hay cambios sin aplicar.', { exact: false }).waitFor()
  await page.getByRole('button', { name: 'Aplicar filtros' }).click()
  await page.getByRole('button', { name: 'Aplicar filtros' }).waitFor()
  assert.equal(peticiones.length, 6)
  assert.ok(peticiones.every((url) => url.searchParams.get('sector_id') === '2' && url.searchParams.get('tipo_comida_id') === '1' && url.searchParams.get('tipo_menu_id') === '2'))
  assert.ok(peticiones.some((url) => url.searchParams.get('agrupamiento') === 'semana'))
  assert.deepEqual(await page.locator('table').first().locator('tbody td').allTextContents(), ['Total del período', '7', '4', '3'])
  assert.equal(await page.getByText('Hay cambios sin aplicar.', { exact: false }).count(), 0)
  peticiones = []
  await page.getByRole('button', { name: 'Borrar filtros' }).click()
  await page.getByRole('button', { name: 'Aplicar filtros' }).waitFor()
  assert.equal(await page.getByLabel('Desde', { exact: true }).inputValue(), desdeInicial)
  assert.equal(await page.getByLabel('Hasta', { exact: true }).inputValue(), hastaInicial)
  for (const nombre of ['Sector', 'Comida', 'Tipo de menú']) {
    assert.equal(await page.getByLabel(nombre, { exact: true }).inputValue(), '')
  }
  assert.equal(await page.getByLabel('Evolución agrupada por').inputValue(), 'dia')
  assert.equal(peticiones.length, 6)
  assert.ok(peticiones.every((url) => !url.searchParams.has('sector_id') && !url.searchParams.has('tipo_comida_id') && !url.searchParams.has('tipo_menu_id')))
  assert.ok(peticiones.some((url) => url.searchParams.get('agrupamiento') === 'dia'))
  assert.deepEqual(await page.locator('table').first().locator('tbody td').allTextContents(), ['Total del período', '12', '8', '5'])
  await page.getByLabel('Desde', { exact: true }).fill('2027-01-01')
  await page.getByRole('button', { name: 'Aplicar filtros' }).click()
  await page.getByText('La fecha hasta no puede ser anterior a la fecha desde.').waitFor()
  await page.getByLabel('Desde', { exact: true }).fill('2026-11-01')
  vacio = true
  await page.getByRole('button', { name: 'Aplicar filtros' }).click()
  await page.getByText('No hay comidas para estos filtros').waitFor()
  assert.equal(await page.locator('canvas').count(), 0)
  vacio = false
  fallo = true
  await page.getByRole('button', { name: 'Aplicar filtros' }).click()
  await page.getByRole('button', { name: 'Reintentar' }).waitFor()
  fallo = false
  await page.getByRole('button', { name: 'Reintentar' }).click()
  await page.locator('canvas').nth(3).waitFor()
  assert.deepEqual(errores, [])
  console.log('Reportes: gráficos, tablas, filtros, vacío, error/reintento y 3 resoluciones OK')
} finally {
  await browser.close()
}
