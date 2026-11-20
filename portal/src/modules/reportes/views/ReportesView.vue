<script setup lang="ts">
import { ArrowLeftIcon, ArrowRightIcon, XIcon } from '@lucide/vue'
import { computed, nextTick, onMounted, ref } from 'vue'
import type { ApiError } from '@/api/http'
import EstadoVacio from '@/components/EstadoVacio.vue'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import GraficoReporte from '../components/GraficoReporte.vue'
import IndicadoresReporte from '../components/IndicadoresReporte.vue'
import { hayDatos, type FilaGrafico, type ResumenIndicadores } from '../datosGraficos'
import { exportarIndicadores, exportarReporte, listarTiposMenu, obtenerIndicadores, obtenerReporte } from '../services/reportesService'
import { listarTiposComida, listarTodosLosSectores } from '@/modules/autorizacion/services/autorizacionService'
import { formatearFecha } from '@/modules/autorizacion/periodos'
import ModuleHeader from '@/components/ModuleHeader.vue'
import SurfacePanel from '@/components/SurfacePanel.vue'

interface Opcion { id: number; nombre: string }
const hoy = new Date()
const fechaLocal = (fecha: Date) => `${fecha.getFullYear()}-${String(fecha.getMonth() + 1).padStart(2, '0')}-${String(fecha.getDate()).padStart(2, '0')}`
const desdeInicial = fechaLocal(new Date(hoy.getFullYear(), hoy.getMonth(), 1))
const hastaInicial = fechaLocal(hoy)
const desde = ref(desdeInicial)
const hasta = ref(hastaInicial)
const TODOS = 'todos'
const sector = ref(TODOS)
const comida = ref(TODOS)
const menu = ref(TODOS)
const estado = ref(TODOS)
const condicion = ref('todas')
const periodo = ref('dia')
const agrupamiento = ref(['dia'])
const agrupamientos = [
  { valor: 'dia', etiqueta: 'Día' }, { valor: 'semana', etiqueta: 'Semana' },
  { valor: 'mes', etiqueta: 'Mes' }, { valor: 'sector', etiqueta: 'Sector' },
  { valor: 'comida', etiqueta: 'Comida' }, { valor: 'tipo_menu', etiqueta: 'Menú' },
]
const sectores = ref<Opcion[]>([])
const comidas = ref<Opcion[]>([])
const menus = ref<Opcion[]>([])
const cargando = ref(false)
const catalogosListos = ref(false)
const error = ref('')
const exportando = ref(false)
const errorExportacion = ref('')
const avisoExportacion = ref<{ focus: () => void } | null>(null)
const ultimaExportacion = ref<{ agrupamiento?: string; indicadores: boolean } | null>(null)
const errores = ref<Record<string, unknown>>({})
const datos = ref<{ total: FilaGrafico[]; sector: FilaGrafico[]; menu: FilaGrafico[]; tiempo: FilaGrafico[]; indicadores: ResumenIndicadores } | null>(null)
const conDatos = computed(() => datos.value && hayDatos(datos.value.total))
const seleccion = computed(() => ({ desde: desde.value, hasta: hasta.value, sector: sector.value, comida: comida.value, menu: menu.value, estado: estado.value, condicion: condicion.value, periodo: periodo.value, agrupamiento: agrupamiento.value.join(',') }))
const aplicados = ref<typeof seleccion.value | null>(null)
const nombreAgrupamiento = computed(() => aplicados.value?.agrupamiento.split(',').map(etiquetaCriterio).join(' - ') ?? '')
const criteriosElegidos = computed(() => agrupamiento.value.map((valor) => ({ valor, etiqueta: etiquetaCriterio(valor) })))
const criteriosDisponibles = computed(() => agrupamientos.filter(({ valor }) => !agrupamiento.value.includes(valor)))
const hayCambios = computed(() => aplicados.value && (
  Object.keys(seleccion.value) as (keyof typeof seleccion.value)[]
).some((campo) => seleccion.value[campo] !== aplicados.value?.[campo]))

function etiquetaCriterio(valor: string) {
  return agrupamientos.find((opcion) => opcion.valor === valor)?.etiqueta ?? valor
}

function agregarCriterio(valor: unknown) {
  const opcion = criteriosDisponibles.value.find((criterio) => criterio.valor === valor)
  if (!opcion) return
  agrupamiento.value.push(opcion.valor)
  delete errores.value.agrupamiento
}

async function quitarCriterio(valor: string) {
  agrupamiento.value = agrupamiento.value.filter((criterio) => criterio !== valor)
  await nextTick()
  document.getElementById('agregar-criterio')?.focus()
}

async function moverCriterio(valor: string, paso: number, evento: MouseEvent) {
  const indice = agrupamiento.value.indexOf(valor)
  const destino = indice + paso
  if (indice < 0 || destino < 0 || destino >= agrupamiento.value.length) return
  const boton = evento.currentTarget as HTMLButtonElement
  agrupamiento.value.splice(indice, 1)
  agrupamiento.value.splice(destino, 0, valor)
  await nextTick()
  boton.focus()
}

function borrarFiltros() {
  desde.value = desdeInicial
  hasta.value = hastaInicial
  sector.value = TODOS
  comida.value = TODOS
  menu.value = TODOS
  estado.value = TODOS
  condicion.value = 'todas'
  periodo.value = 'dia'
  agrupamiento.value = ['dia']
  consultar()
}

function parametros(filtros: typeof seleccion.value) {
  return {
    fecha_desde: filtros.desde, fecha_hasta: filtros.hasta,
    sector_id: filtros.sector === TODOS ? undefined : filtros.sector,
    tipo_comida_id: filtros.comida === TODOS ? undefined : filtros.comida,
    tipo_menu_id: filtros.menu === TODOS ? undefined : filtros.menu,
    estado: filtros.estado === TODOS ? undefined : filtros.estado,
    condicion: filtros.condicion,
  }
}

async function descargar(agrupamiento?: string, indicadores = false) {
  if (!aplicados.value || exportando.value || cargando.value) return
  ultimaExportacion.value = { agrupamiento, indicadores }
  errorExportacion.value = ''
  exportando.value = true
  try {
    const filtros = { ...parametros(aplicados.value), agrupamiento }
    const respuesta = indicadores ? await exportarIndicadores(filtros) : await exportarReporte(filtros)
    const url = URL.createObjectURL(respuesta.data)
    const enlace = document.createElement('a')
    enlace.href = url
    enlace.download = `${indicadores ? 'indicadores' : 'reporte'}-${agrupamiento?.replaceAll(',', '-') ?? 'totales'}.csv`
    enlace.click()
    URL.revokeObjectURL(url)
  } catch {
    errorExportacion.value = 'No se pudo exportar el reporte. Volvé a intentar.'
    await nextTick()
    avisoExportacion.value?.focus()
  } finally {
    exportando.value = false
  }
}

async function cargarCatalogos() {
  const [todos, tipos, tiposMenu] = await Promise.all([listarTodosLosSectores(), listarTiposComida(), listarTiposMenu()])
  sectores.value = todos
  comidas.value = tipos.data
  menus.value = tiposMenu.data
  catalogosListos.value = true
}

async function consultar() {
  if (cargando.value || exportando.value) return
  errores.value = {}
  if (!desde.value) errores.value.fecha_desde = 'Indicá la fecha desde.'
  if (!hasta.value) errores.value.fecha_hasta = 'Indicá la fecha hasta.'
  if (desde.value > hasta.value) errores.value.fecha_hasta = 'La fecha hasta no puede ser anterior a la fecha desde.'
  if (!agrupamiento.value.length) errores.value.agrupamiento = 'Elegí al menos un criterio.'
  if (Object.keys(errores.value).length) return
  const nuevaSeleccion = { ...seleccion.value }
  cargando.value = true
  error.value = ''
  errorExportacion.value = ''
  ultimaExportacion.value = null
  try {
    if (!catalogosListos.value) await cargarCatalogos()
    const filtros = parametros(nuevaSeleccion)
    const resumir = async (agrupamiento: string) => {
      const params = { ...filtros, agrupamiento }
      return (await obtenerReporte(params)).data
    }
    const [porSector, porMenu, temporal, indicadores] = await Promise.all([
      resumir('sector'), resumir('tipo_menu'), resumir(nuevaSeleccion.periodo),
      obtenerIndicadores({ ...filtros, agrupamiento: nuevaSeleccion.agrupamiento }),
    ])
    datos.value = {
      total: [{ etiqueta: 'Total del período', pedidas: porSector.pedidas, autorizadas: porSector.autorizadas, entregadas: porSector.entregadas }],
      sector: porSector.grupos, menu: porMenu.grupos, tiempo: temporal.grupos,
      indicadores: indicadores.data,
    }
    aplicados.value = nuevaSeleccion
  } catch (e) {
    const api = e as ApiError
    errores.value = api.errores ?? {}
    error.value = api.mensaje || 'No se pudieron cargar los reportes. Volvé a intentar.'
  } finally {
    cargando.value = false
  }
}
onMounted(consultar)
</script>

<template>
  <section class="grid min-w-0 gap-6" aria-labelledby="titulo-modulo" :aria-busy="cargando">
    <ModuleHeader title-id="titulo-modulo" eyebrow="Módulo Servicio de Alimentación" description="Evolución y distribución de comidas del período seleccionado.">
      <template #title>Reportes y <em class="destacado">estadísticas</em></template>
    </ModuleHeader>
    <SurfacePanel id="filtros-reportes" as="form" novalidate @submit.prevent="consultar">
      <details class="filtros-desplegables">
        <summary>Filtros de reportes</summary>
      <fieldset :disabled="cargando || exportando" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <legend class="visualmente-oculto">Filtros de reportes</legend>
        <div class="campo"><Label for="desde">Desde</Label><Input id="desde" v-model="desde" class="control" type="date" required :aria-invalid="!!errores.fecha_desde" aria-describedby="error-desde" /><p id="error-desde" class="error-campo">{{ errores.fecha_desde }}</p></div>
        <div class="campo"><Label for="hasta">Hasta</Label><Input id="hasta" v-model="hasta" class="control" type="date" required :aria-invalid="!!errores.fecha_hasta" aria-describedby="error-hasta" /><p id="error-hasta" class="error-campo">{{ errores.fecha_hasta }}</p></div>
        <div class="campo">
          <Label for="sector">Sector</Label>
          <Select v-model="sector" :disabled="cargando || exportando">
            <SelectTrigger id="sector" class="control"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem :value="TODOS">Todos los sectores</SelectItem>
              <SelectItem v-for="opcion in sectores" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div class="campo">
          <Label for="comida">Comida</Label>
          <Select v-model="comida" :disabled="cargando || exportando">
            <SelectTrigger id="comida" class="control"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem :value="TODOS">Todas las comidas</SelectItem>
              <SelectItem v-for="opcion in comidas" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div class="campo">
          <Label for="menu">Tipo de menú</Label>
          <Select v-model="menu" :disabled="cargando || exportando">
            <SelectTrigger id="menu" class="control"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem :value="TODOS">Todos los menús</SelectItem>
              <SelectItem v-for="opcion in menus" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div class="campo">
          <Label for="estado">Estado del pedido</Label>
          <Select v-model="estado" :disabled="cargando || exportando">
            <SelectTrigger id="estado" class="control" :aria-invalid="!!errores.estado" aria-describedby="error-estado"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem :value="TODOS">Todos los estados</SelectItem>
              <SelectItem value="confirmado">Confirmado</SelectItem>
              <SelectItem value="autorizado">Autorizado</SelectItem>
              <SelectItem value="rechazado">Rechazado</SelectItem>
            </SelectContent>
          </Select>
          <p id="error-estado" class="error-campo">{{ errores.estado }}</p>
        </div>
        <div class="campo">
          <Label for="condicion">Condición</Label>
          <Select v-model="condicion" :disabled="cargando || exportando">
            <SelectTrigger id="condicion" class="control" :aria-invalid="!!errores.condicion" aria-describedby="error-condicion"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="todas">Todas (incluye sin condición)</SelectItem>
              <SelectItem value="regular">Regular</SelectItem>
              <SelectItem value="excepcion">Excepción</SelectItem>
            </SelectContent>
          </Select>
          <p id="error-condicion" class="error-campo">{{ errores.condicion }}</p>
        </div>
        <div class="acciones-filtros flex flex-wrap gap-3 sm:col-span-2 lg:col-span-3">
          <Button variant="blue" size="touch" type="submit">{{ cargando ? 'Aplicando…' : 'Aplicar filtros' }}</Button>
          <Button type="button" size="touch" variant="outline" @click="borrarFiltros">Borrar filtros</Button>
        </div>
      </fieldset>
      </details>
    </SurfacePanel>
    <p v-if="hayCambios" role="status">Hay cambios sin aplicar. Los indicadores, gráficos y exportaciones muestran la última consulta.</p>
    <p v-if="datos && aplicados" class="muted">Período aplicado: {{ formatearFecha(aplicados.desde) }} al {{ formatearFecha(aplicados.hasta) }}.</p>
    <SurfacePanel v-if="error" as="div" class="alerta" role="alert"><p>{{ error }}</p><Button variant="outline" size="touch" :disabled="cargando" @click="consultar">Reintentar</Button></SurfacePanel>
    <SurfacePanel v-if="errorExportacion && ultimaExportacion" as="div" ref="avisoExportacion" class="alerta alerta--error" role="alert" tabindex="-1">
      <p class="error">{{ errorExportacion }}</p>
      <Button type="button" variant="outline" size="touch" class="mt-3" :disabled="exportando || cargando" @click="descargar(ultimaExportacion.agrupamiento, ultimaExportacion.indicadores)">Reintentar exportación</Button>
    </SurfacePanel>
    <p v-if="exportando" role="status">Generando archivo CSV…</p>
    <CargandoIndicador v-if="cargando" texto="Cargando reportes…" />
    <IndicadoresReporte seccion="resumen" :datos="datos?.indicadores ?? null" :agrupamiento="nombreAgrupamiento" :exportando="exportando || cargando" />
    <section class="grid min-w-0 gap-4" aria-labelledby="titulo-graficos">
      <SurfacePanel as="div">
        <h2 id="titulo-graficos">Gráficos del período</h2>
        <div class="opciones-reporte">
          <div class="campo">
            <Label for="periodo">Evolución agrupada por</Label>
            <Select v-model="periodo" :disabled="cargando || exportando">
              <SelectTrigger id="periodo" class="control"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="dia">Día</SelectItem>
                <SelectItem value="semana">Semana (desde el lunes)</SelectItem>
                <SelectItem value="mes">Mes (desde el día 1)</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <Button type="submit" form="filtros-reportes" variant="outline" size="touch" :disabled="cargando || exportando || !hayCambios">Aplicar cambios</Button>
        </div>
      </SurfacePanel>
      <div v-if="datos && conDatos" class="grid min-w-0 gap-6 xl:grid-cols-2">
        <GraficoReporte titulo="Pedidas, autorizadas y entregadas" dimension="Período" :filas="datos.total" tipo="doughnut" :exportando="exportando || cargando" @exportar="descargar()" />
        <GraficoReporte titulo="Evolución temporal" dimension="Inicio del período" :filas="datos.tiempo" tipo="line" :exportando="exportando || cargando" @exportar="descargar(aplicados?.periodo)" />
        <GraficoReporte titulo="Distribución por sector" dimension="Sector" :filas="datos.sector" :exportando="exportando || cargando" @exportar="descargar('sector')" />
        <GraficoReporte titulo="Distribución por tipo de menú" dimension="Tipo de menú" :filas="datos.menu" :exportando="exportando || cargando" @exportar="descargar('tipo_menu')" />
      </div>
      <EstadoVacio v-else-if="datos" titulo="No hay comidas para estos filtros" descripcion="Probá otro período o modificá los filtros para consultar los gráficos." />
    </section>
    <section class="grid min-w-0 gap-4" aria-label="Agrupación de indicadores">
      <IndicadoresReporte seccion="agrupaciones" :datos="datos?.indicadores ?? null" :agrupamiento="nombreAgrupamiento" :exportando="exportando || cargando" @exportar="descargar(aplicados?.agrupamiento, true)">
        <fieldset class="agrupacion" :disabled="cargando || exportando">
          <legend>Agrupar indicadores por</legend>
          <p id="ayuda-agrupamiento" class="muted">El primer criterio se usa como agrupación principal. Podés cambiar el orden con las flechas.</p>
          <div class="opciones-reporte">
            <div class="campo">
              <Label for="agregar-criterio" class="visualmente-oculto">Agregar criterio</Label>
              <Select model-value="" :disabled="cargando || exportando || !criteriosDisponibles.length" @update:model-value="agregarCriterio">
                <SelectTrigger id="agregar-criterio" class="control" :aria-invalid="!!errores.agrupamiento" :aria-describedby="errores.agrupamiento ? 'ayuda-agrupamiento error-agrupamiento' : 'ayuda-agrupamiento'">
                  <SelectValue :placeholder="criteriosDisponibles.length ? 'Agregar criterio' : 'Todos los criterios elegidos'" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem v-for="opcion in criteriosDisponibles" :key="opcion.valor" :value="opcion.valor">{{ opcion.etiqueta }}</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <Button type="submit" form="filtros-reportes" variant="outline" size="touch" :disabled="cargando || exportando || !hayCambios">Aplicar cambios</Button>
          </div>
          <ol v-if="criteriosElegidos.length" class="lista-criterios" role="list" aria-label="Criterios elegidos">
            <li v-for="(criterio, indice) in criteriosElegidos" :key="criterio.valor">
              <span class="criterio-nombre"><span class="criterio-posicion" aria-hidden="true">{{ indice + 1 }}</span>{{ criterio.etiqueta }}</span>
              <div class="acciones-criterio">
                <Button type="button" variant="ghost" size="icon-lg" :aria-label="`Mover ${criterio.etiqueta} a la izquierda`" :title="`Mover ${criterio.etiqueta} a la izquierda`" :aria-disabled="indice === 0" @click="moverCriterio(criterio.valor, -1, $event)">
                  <ArrowLeftIcon aria-hidden="true" />
                </Button>
                <Button type="button" variant="ghost" size="icon-lg" :aria-label="`Mover ${criterio.etiqueta} a la derecha`" :title="`Mover ${criterio.etiqueta} a la derecha`" :aria-disabled="indice === criteriosElegidos.length - 1" @click="moverCriterio(criterio.valor, 1, $event)">
                  <ArrowRightIcon aria-hidden="true" />
                </Button>
                <Button type="button" variant="destructive" size="icon-lg" :aria-label="`Quitar ${criterio.etiqueta}`" :title="`Quitar ${criterio.etiqueta}`" @click="quitarCriterio(criterio.valor)">
                  <XIcon aria-hidden="true" />
                </Button>
              </div>
            </li>
          </ol>
          <p id="error-agrupamiento" v-if="errores.agrupamiento" class="error-campo">{{ errores.agrupamiento }}</p>
        </fieldset>
      </IndicadoresReporte>
    </section>
    <p v-if="!datos && !error && !cargando" role="status">Seleccioná los filtros y pulsá Aplicar filtros.</p>
  </section>
</template>

<style scoped>
:deep(.surface-panel) { background: var(--color-input); }
.filtros-desplegables > summary { color: var(--color-bosque); font-size: var(--text-heading-sm); font-weight: 700; cursor: pointer; }
.filtros-desplegables[open] > summary { margin-bottom: 16px; padding-bottom: 16px; border-bottom: 1px solid var(--color-plata); }
.muted { color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.error { color: var(--color-error); }
.campo { display: grid; align-content: start; gap: 8px; min-width: 0; }
.opciones-reporte { display: flex; flex-wrap: wrap; align-items: end; gap: 12px; }
.opciones-reporte .campo { flex: 1 1 180px; max-width: 320px; }
.agrupacion { display: grid; gap: 10px; min-width: 0; margin: 0; }
.agrupacion legend { margin-bottom: 6px; }
.agrupacion .muted { margin: 0; }
.lista-criterios { display: flex; flex-wrap: wrap; gap: 8px; padding: 0; margin: 0; list-style: none; }
.lista-criterios li {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 12px;
  padding: 4px 8px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-brote);
}
.criterio-nombre { display: inline-flex; align-items: center; gap: 10px; font-weight: 600; }
.criterio-posicion {
  display: grid; place-items: center; width: 26px; height: 26px;
  background: var(--color-menta-palida); color: var(--color-bosque); border-radius: var(--radius-pills);
  font-size: var(--text-caption);
}
.acciones-criterio { display: flex; gap: 4px; }
.acciones-criterio button { min-width: var(--touch-target); min-height: var(--touch-target); }
.acciones-criterio button[aria-disabled='true'] { opacity: .4; cursor: default; }
#titulo-graficos { font-size: var(--text-heading-sm); }
.control { width: 100%; min-width: 0; min-height: 48px; border-color: var(--color-piedra); background-color: var(--color-input); }
.control :deep([data-slot='select-value']) { display: block; overflow: hidden; text-overflow: ellipsis; }
.error-campo { min-height: 1em; margin: 0; color: var(--color-error); font-size: var(--text-body-sm); }
.alerta { display: grid; justify-items: start; gap: 12px; }
.alerta p { margin: 0; }
.alerta--error { border-color: var(--color-error); }
fieldset { border: 0; padding: 0; }
legend { font-weight: 700; }
@media (max-width: 767px) {
  .opciones-reporte .campo { max-width: none; flex-basis: 100%; }
  .acciones-filtros > button { width: 100%; }
}
</style>
