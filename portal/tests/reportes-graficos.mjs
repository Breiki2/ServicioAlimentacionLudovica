// Requiere Playwright y el portal en http://127.0.0.1:5174; la API se simula.
import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'

const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' })
try {
  const page = await browser.newPage()
  const selector = (nombre) => page.getByRole('combobox', { name: nombre, exact: true })
  async function seleccionar(nombre, opcion) {
    await selector(nombre).click()
    const desplegable = page.getByRole('listbox')
    await desplegable.getByRole('option', { name: opcion, exact: true }).click()
    await desplegable.waitFor({ state: 'hidden' })
  }
  const listaCriterios = page.getByRole('list', { name: 'Criterios elegidos' })
  const quitarCriterios = listaCriterios.getByRole('button', { name: /^Quitar / })
  const criterios = () => quitarCriterios.evaluateAll((botones) => botones.map(
    (boton) => boton.getAttribute('aria-label').replace('Quitar ', ''),
  ))
  async function agruparPor(...opciones) {
    for (const boton of (await quitarCriterios.all()).reverse()) await boton.click()
    for (const opcion of opciones) await seleccionar('Agregar criterio', opcion)
  }
  const tablasGraficos = page.locator('section[aria-label]:has(canvas) table')
  const exportadoresGraficos = page.locator('section[aria-label]:has(canvas)').getByRole('button', { name: /^Exportar CSV:/ })
  const indicadores = page.locator('section[aria-labelledby="titulo-indicadores"]')
  const agrupados = page.locator('section[aria-labelledby="titulo-agrupaciones"]')
  const errores = []
  page.on('pageerror', (error) => errores.push(error.message))
  let vacio = false
  let fallo = false
  let falloExportacion = null
  let bloquearExportacion = false
  let liberarExportacion
  let descargas = 0
  page.on('download', () => descargas++)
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
      if (url.searchParams.has('formato')) {
        if (bloquearExportacion) await new Promise((resolve) => { liberarExportacion = resolve })
        if (falloExportacion === 'servidor') return route.fulfill({ status: 500, json: { error: 'Fallo de exportación de prueba' } })
        if (falloExportacion === 'red') return route.abort()
      }
      if (fallo) return route.fulfill({ status: 500, json: { error: 'Error de prueba' } })
      assert.ok(path.endsWith('/reports') || path.endsWith('/indicators'))
      const agrupamiento = url.searchParams.get('agrupamiento')
      const grupos = ['sector', 'tipo_menu', 'comida'].includes(agrupamiento) ? [1, 2] : ['2026-11-01', '2026-11-02']
      const etiquetas = agrupamiento === 'sector' ? ['Guardia', 'Residentes'] : agrupamiento === 'tipo_menu' ? ['General', 'Celíaco'] : agrupamiento === 'comida' ? ['Almuerzo', 'Cena'] : ['01/11/2026', '02/11/2026']
      data = vacio ? { pedidas: 0, autorizadas: 0, entregadas: 0, grupos: [] } : {
        pedidas: 12, autorizadas: 8, entregadas: 5,
        grupos: grupos.map((grupo, i) => ({ grupo, etiqueta: etiquetas[i], pedidas: i ? 5 : 7, autorizadas: 4, entregadas: i ? 2 : 3 })),
      }
      if (!vacio && url.searchParams.has('sector_id')) {
        const grupo = ['sector', 'tipo_menu', 'comida'].includes(agrupamiento) ? 2 : '2026-11-01'
        data = {
          pedidas: 7, autorizadas: 4, entregadas: 3,
          grupos: [{ grupo, etiqueta: etiquetas[['sector', 'tipo_menu', 'comida'].includes(agrupamiento) ? 1 : 0], pedidas: 7, autorizadas: 4, entregadas: 3 }],
        }
      }
      if (path.endsWith('/indicators')) {
        const completar = (fila, indice) => ({
          ...fila,
          regulares: vacio || url.searchParams.has('sector_id') ? 0 : indice === 0 ? 5 : 2,
          excepciones: vacio ? 0 : url.searchParams.has('sector_id') ? fila.pedidas : indice === 0 ? 1 : 2,
          sin_condicion: vacio || url.searchParams.has('sector_id') ? 0 : 1,
          diferencia_pedidas_autorizadas: fila.pedidas - fila.autorizadas,
          diferencia_autorizadas_entregadas: fila.autorizadas - fila.entregadas,
        })
        data.grupos = data.grupos.map(completar)
        data = { ...data, regulares: data.grupos.reduce((s, f) => s + f.regulares, 0), excepciones: data.grupos.reduce((s, f) => s + f.excepciones, 0), sin_condicion: data.grupos.reduce((s, f) => s + f.sin_condicion, 0), diferencia_pedidas_autorizadas: data.pedidas - data.autorizadas, diferencia_autorizadas_entregadas: data.autorizadas - data.entregadas }
        if (!vacio && ['semana', 'mes'].includes(agrupamiento)) {
          data.grupos = [{ ...data, grupo: '2026-11-01', etiqueta: '01/11/2026' }]
        }
        if (agrupamiento === 'sector,comida') {
          data.grupos = data.grupos.map((fila, i) => ({
            ...fila, grupo: [i + 1, 1], etiqueta: `${i ? 'Residentes' : 'Guardia'} - Almuerzo`,
          }))
        }
      }
      if (url.searchParams.get('formato') === 'csv') {
        const filas = agrupamiento ? data.grupos : [{ etiqueta: 'Total del período', ...data }]
        const campos = path.endsWith('/indicators') ? ['etiqueta', 'pedidas', 'regulares', 'excepciones', 'sin_condicion', 'autorizadas', 'entregadas', 'diferencia_pedidas_autorizadas', 'diferencia_autorizadas_entregadas'] : ['etiqueta', 'pedidas', 'autorizadas', 'entregadas']
        const contenido = '\ufeff' + campos.join(',') + '\r\n' + filas.map((f) => campos.map((c) => f[c]).join(',') + '\r\n').join('')
        return route.fulfill({ contentType: 'text/csv', body: contenido })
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
  assert.deepEqual(await indicadores.locator('dd').allTextContents(), ['12', '7', '3', '2', '8', '5', '4', '3'])
  assert.equal(await agrupados.locator('summary').innerText(), 'Totales por día')
  assert.equal(await agrupados.locator('table').isVisible(), false)
  assert.deepEqual(await criterios(), ['Día'])
  const graficos = page.getByRole('region', { name: 'Gráficos del período', exact: true })
  assert.equal(await graficos.getByRole('combobox', { name: 'Evolución agrupada por' }).innerText(), 'Día')
  const desdeInicial = await page.getByLabel('Desde', { exact: true }).inputValue()
  const hastaInicial = await page.getByLabel('Hasta', { exact: true }).inputValue()
  await page.getByText('Ver tabla de datos: pedidas, autorizadas y entregadas', { exact: true }).click()
  assert.deepEqual(await tablasGraficos.first().locator('tbody td').allTextContents(), ['Total del período', '12', '8', '5'])
  await page.getByText('Ver tabla de datos: distribución por sector', { exact: true }).click()
  assert.deepEqual(await tablasGraficos.nth(2).locator('tbody td').allTextContents(), ['Guardia', '7', '4', '3', 'Residentes', '5', '4', '2'])
  await page.getByText('Ver tabla de datos: evolución temporal', { exact: true }).click()
  assert.deepEqual(await tablasGraficos.nth(1).locator('tbody td').allTextContents(), ['01/11/2026', '7', '4', '3', '02/11/2026', '5', '4', '2'])
  await page.getByText('Ver tabla de datos: distribución por tipo de menú', { exact: true }).click()
  assert.deepEqual(await tablasGraficos.nth(3).locator('tbody td').allTextContents(), ['General', '7', '4', '3', 'Celíaco', '5', '4', '2'])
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
  await seleccionar('Sector', 'Residentes')
  await seleccionar('Comida', 'Almuerzo')
  await seleccionar('Tipo de menú', 'Celíaco')
  await seleccionar('Estado del pedido', 'Autorizado')
  await seleccionar('Condición', 'Excepción')
  await seleccionar('Evolución agrupada por', 'Semana (desde el lunes)')
  assert.equal(await page.locator('canvas').count(), 4)
  assert.ok(await canvasInicial.evaluate((canvas) => canvas.isConnected))
  assert.equal(peticiones.length, 0)
  await page.getByText('Hay cambios sin aplicar.', { exact: false }).waitFor()
  const pendiente = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Exportar CSV: Pedidas, autorizadas y entregadas', exact: true }).click()
  const descargaPendiente = await pendiente
  assert.match(await readFile(await descargaPendiente.path(), 'utf8'), /Total del período,12,8,5/)
  assert.ok(!peticiones[0].searchParams.has('estado'))
  assert.equal(peticiones[0].searchParams.get('condicion'), 'todas')
  peticiones = []
  await page.getByRole('button', { name: 'Aplicar filtros' }).click()
  await page.getByRole('button', { name: 'Aplicar filtros' }).waitFor()
  assert.equal(peticiones.length, 4)
  assert.ok(peticiones.every((url) => url.searchParams.get('sector_id') === '2' && url.searchParams.get('tipo_comida_id') === '1' && url.searchParams.get('tipo_menu_id') === '2'))
  assert.ok(peticiones.every((url) => url.searchParams.get('estado') === 'autorizado' && url.searchParams.get('condicion') === 'excepcion'))
  assert.ok(peticiones.some((url) => url.searchParams.get('agrupamiento') === 'semana'))
  assert.deepEqual(await tablasGraficos.first().locator('tbody td').allTextContents(), ['Total del período', '7', '4', '3'])
  assert.deepEqual(await indicadores.locator('dd').allTextContents(), ['7', '0', '7', '0', '4', '3', '3', '1'])
  assert.equal(await page.getByText('Hay cambios sin aplicar.', { exact: false }).count(), 0)
  for (let indice = 0; indice < 4; indice++) {
    const descargado = page.waitForEvent('download')
    await exportadoresGraficos.nth(indice).click()
    const archivo = await descargado
    const csv = (await readFile(await archivo.path(), 'utf8')).replace(/^\ufeff/, '').trim().split('\r\n')
    const valores = await tablasGraficos.nth(indice).locator('tbody td').allTextContents()
    assert.equal(csv[1], valores.join(','))
  }
  peticiones = []
  await page.getByRole('button', { name: 'Borrar filtros' }).click()
  await page.getByRole('button', { name: 'Aplicar filtros' }).waitFor()
  assert.equal(await page.getByLabel('Desde', { exact: true }).inputValue(), desdeInicial)
  assert.equal(await page.getByLabel('Hasta', { exact: true }).inputValue(), hastaInicial)
  for (const [nombre, opcion] of [
    ['Sector', 'Todos los sectores'], ['Comida', 'Todas las comidas'],
    ['Tipo de menú', 'Todos los menús'], ['Estado del pedido', 'Todos los estados'],
    ['Condición', 'Todas (incluye sin condición)'],
    ['Evolución agrupada por', 'Día'],
  ]) {
    assert.equal(await selector(nombre).innerText(), opcion)
  }
  assert.deepEqual(await criterios(), ['Día'])
  assert.equal(peticiones.length, 4)
  assert.ok(peticiones.every((url) => !url.searchParams.has('sector_id') && !url.searchParams.has('tipo_comida_id') && !url.searchParams.has('tipo_menu_id')))
  assert.ok(peticiones.every((url) => !url.searchParams.has('estado')))
  assert.ok(peticiones.some((url) => url.searchParams.get('agrupamiento') === 'dia'))
  assert.deepEqual(await tablasGraficos.first().locator('tbody td').allTextContents(), ['Total del período', '12', '8', '5'])
  for (const [valor, etiqueta] of [['dia', 'Día'], ['semana', 'Semana'], ['mes', 'Mes'], ['sector', 'Sector'], ['comida', 'Comida'], ['tipo_menu', 'Menú']]) {
    const tituloAnterior = await agrupados.locator('summary').innerText()
    const peticionesAntes = peticiones.length
    await agruparPor(etiqueta)
    assert.equal(await agrupados.locator('summary').innerText(), tituloAnterior)
    assert.equal(peticiones.length, peticionesAntes)
    if (valor === 'dia') await page.getByRole('button', { name: 'Aplicar filtros' }).click()
    else await indicadores.getByRole('button', { name: 'Aplicar cambios' }).click()
    await page.getByRole('button', { name: 'Aplicar filtros' }).waitFor()
    assert.equal(await agrupados.locator('summary').innerText(), `Totales por ${etiqueta.toLocaleLowerCase('es')}`)
    if (!await agrupados.locator('table').isVisible()) await agrupados.locator('summary').click()
    assert.ok(peticiones.some((url) => url.pathname.endsWith('/indicators') && url.searchParams.get('agrupamiento') === valor))
    assert.deepEqual(await indicadores.locator('dd').allTextContents(), ['12', '7', '3', '2', '8', '5', '4', '3'])
    const descargado = page.waitForEvent('download')
    await page.getByRole('button', { name: 'Exportar CSV: indicadores agrupados', exact: true }).click()
    const archivo = await descargado
    const csv = (await readFile(await archivo.path(), 'utf8')).trim().split('\r\n')
    const filas = await agrupados.locator('tbody tr').all()
    assert.equal(csv.length, filas.length + 1)
    for (let i = 0; i < filas.length; i++) {
      assert.equal(csv[i + 1], (await filas[i].locator('td').allTextContents()).join(','))
    }
    assert.deepEqual(await agrupados.locator('tfoot td').allTextContents(), ['Total del período', '12', '7', '3', '2', '8', '5', '4', '3'])
  }
  const avisoExportacion = page.getByRole('alert').filter({ hasText: 'No se pudo exportar el reporte.' })
  for (const [nombre, tabla, filename] of [
    ['Exportar CSV: indicadores agrupados', agrupados.locator('table'), 'indicadores-tipo_menu.csv'],
    ['Exportar CSV: Distribución por sector', tablasGraficos.nth(2), 'reporte-sector.csv'],
  ]) {
    for (const falla of ['servidor', 'red']) {
      const descargasAntes = descargas
      const valoresAntes = await tabla.locator('tbody td').allTextContents()
      falloExportacion = falla
      await page.getByRole('button', { name: nombre, exact: true }).click()
      await avisoExportacion.waitFor()
      await page.getByText('Generando archivo CSV…', { exact: true }).waitFor({ state: 'hidden' })
      assert.equal(descargas, descargasAntes)
      assert.ok(await avisoExportacion.evaluate((el) => el === document.activeElement))
      assert.deepEqual(await tabla.locator('tbody td').allTextContents(), valoresAntes)
      const peticionFallida = peticiones.at(-1).href
      // La selección pendiente no debe alterar el archivo que se reintenta.
      await seleccionar('Sector', 'Residentes')
      falloExportacion = null
      bloquearExportacion = true
      liberarExportacion = undefined
      const descargado = page.waitForEvent('download')
      const siguientePeticion = page.waitForRequest((r) => new URL(r.url()).searchParams.get('formato') === 'csv')
      await page.getByRole('button', { name: 'Reintentar exportación', exact: true }).click()
      await siguientePeticion
      await page.getByText('Generando archivo CSV…', { exact: true }).waitFor()
      assert.ok(await selector('Sector').isDisabled())
      assert.ok(await page.getByRole('button', { name: 'Aplicar filtros', exact: true }).isDisabled())
      for (const boton of await page.getByRole('button', { name: /^Exportar CSV:/ }).all()) {
        assert.ok(await boton.isDisabled())
      }
      assert.equal(peticiones.at(-1).href, peticionFallida)
      bloquearExportacion = false
      liberarExportacion()
      const archivo = await descargado
      assert.equal(archivo.suggestedFilename(), filename)
      const csv = (await readFile(await archivo.path(), 'utf8')).trim().split('\r\n')
      const filas = await tabla.locator('tbody tr').all()
      assert.equal(csv.length, filas.length + 1)
      for (let i = 0; i < filas.length; i++) {
        assert.equal(csv[i+1], (await filas[i].locator('td').allTextContents()).join(','))
      }
      assert.equal(await avisoExportacion.count(), 0)
      assert.equal(await selector('Sector').innerText(), 'Residentes')
      await seleccionar('Sector', 'Todos los sectores')
    }
  }
  const peticionesAntesDeAgrupar = peticiones.length
  await agruparPor('Comida', 'Sector')
  assert.deepEqual(await criterios(), ['Comida', 'Sector'])
  const subirSector = listaCriterios.getByRole('button', { name: 'Subir Sector' })
  await subirSector.press('Enter')
  assert.deepEqual(await criterios(), ['Sector', 'Comida'])
  assert.equal(await subirSector.evaluate((boton) => boton === document.activeElement), true)
  assert.ok(await subirSector.isDisabled())
  assert.ok(await listaCriterios.getByRole('button', { name: 'Bajar Comida' }).isDisabled())
  assert.equal(peticiones.length, peticionesAntesDeAgrupar)
  assert.equal(await agrupados.locator('summary').innerText(), 'Totales por menú')
  await indicadores.getByRole('button', { name: 'Aplicar cambios' }).click()
  await agrupados.getByText('Totales por sector - comida', { exact: true }).waitFor()
  assert.deepEqual(await agrupados.locator('tbody tr td:first-child').allTextContents(), [
    'Guardia - Almuerzo', 'Residentes - Almuerzo',
  ])

  falloExportacion = 'servidor'
  await agrupados.getByRole('button', { name: 'Exportar CSV: indicadores agrupados' }).click()
  await avisoExportacion.waitFor()
  const csvFallido = peticiones.at(-1)
  assert.equal(csvFallido.searchParams.get('formato'), 'csv')
  assert.equal(csvFallido.searchParams.get('agrupamiento'), 'sector,comida')
  await agruparPor()
  const consultasAntesDeAplicarVacio = peticiones.length
  await page.getByRole('button', { name: 'Aplicar filtros' }).click()
  await indicadores.getByText('Elegí al menos un criterio.', { exact: true }).waitFor()
  assert.equal(peticiones.length, consultasAntesDeAplicarVacio)
  falloExportacion = null
  const csvDescargado = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Reintentar exportación' }).click()
  const archivoAgrupado = await csvDescargado
  assert.equal(archivoAgrupado.suggestedFilename(), 'indicadores-sector-comida.csv')
  assert.match(await readFile(await archivoAgrupado.path(), 'utf8'), /Guardia - Almuerzo,7,/)
  assert.equal(peticiones.at(-1).href, csvFallido.href)
  await agruparPor('Sector', 'Comida')

  const consultasAntesDeRangoInvalido = peticiones.length
  await page.getByLabel('Desde', { exact: true }).fill('2027-01-01')
  await page.getByRole('button', { name: 'Aplicar filtros' }).click()
  await page.getByText('La fecha hasta no puede ser anterior a la fecha desde.').waitFor()
  assert.equal(peticiones.length, consultasAntesDeRangoInvalido)
  assert.equal(await page.locator('canvas').count(), 4)
  assert.deepEqual(await tablasGraficos.first().locator('tbody td').allTextContents(), ['Total del período', '12', '8', '5'])
  await page.getByLabel('Desde', { exact: true }).fill('2026-11-01')
  vacio = true
  await page.getByRole('button', { name: 'Aplicar filtros' }).click()
  await page.getByText('No hay comidas para estos filtros').waitFor()
  assert.equal(await page.locator('canvas').count(), 0)
  assert.deepEqual(await indicadores.locator('dd').allTextContents(), Array(8).fill('0'))
  assert.equal(await agrupados.count(), 0)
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
