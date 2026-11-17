// Prueba manual: requiere Playwright, el portal en localhost:5173 y el backend en localhost:5000.
import { chromium } from 'playwright'
import assert from 'node:assert/strict'

const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' })
try {
  const page = await browser.newPage()
  await page.goto('http://localhost:5173/login')
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click()
  await page.getByText('Ingresá un correo electrónico válido.').waitFor()
  await page.getByLabel('Correo electrónico').fill('alimentacion@hospital.gob.ar')
  await page.locator('#password').fill('incorrecta')
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click()
  await page.getByText(/contraseña incorrectos/i).waitFor()
  await page.locator('#password').fill('demo1234')
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click()
  await page.waitForURL('**/autorizacion')
  assert.ok(await page.getByRole('heading', { name: 'Autorización de pedidos' }).isVisible())
} finally {
  await browser.close()
}
