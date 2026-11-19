<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import type { ApiError } from '@/api/http'
import EstadoVacio from '@/components/EstadoVacio.vue'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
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
const sector = ref('')
const comida = ref('')
const menu = ref('')
const estado = ref('')
const condicion = ref('todas')
const periodo = ref('dia')
const agrupamiento = ref('dia')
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
const seleccion = computed(() => ({ desde: desde.value, hasta: hasta.value, sector: sector.value, comida: comida.value, menu: menu.value, estado: estado.value, condicion: condicion.value, periodo: periodo.value, agrupamiento: agrupamiento.value }))
const aplicados = ref<typeof seleccion.value | null>(null)
const nombreAgrupamiento = computed(() => agrupamientos.find((grupo) => grupo.valor === aplicados.value?.agrupamiento)?.etiqueta ?? '')
const hayCambios = computed(() => aplicados.value && (
  Object.keys(seleccion.value) as (keyof typeof seleccion.value)[]
).some((campo) => seleccion.value[campo] !== aplicados.value?.[campo]))

function borrarFiltros() {
  desde.value = desdeInicial
  hasta.value = hastaInicial
  sector.value = ''
  comida.value = ''
  menu.value = ''
  estado.value = ''
  condicion.value = 'todas'
  periodo.value = 'dia'
  agrupamiento.value = 'dia'
  consultar()
}

function parametros(filtros: typeof seleccion.value) {
  return {
    fecha_desde: filtros.desde, fecha_hasta: filtros.hasta,
    sector_id: filtros.sector || undefined, tipo_comida_id: filtros.comida || undefined,
    tipo_menu_id: filtros.menu || undefined, estado: filtros.estado || undefined,
    condicion: filtros.condicion,
  }
}

async function descargar(agrupamiento?: string, indicadores = false) {
  if (!aplicados.value || exportando.value || cargando.value) return
  ultimaExportacion.value = { agrupamiento, indicadores }
  errorExportacion.value = ''
  exportando.value = true
  try {
    const exportar = indicadores ? exportarIndicadores : exportarReporte
    const respuesta = await exportar({ ...parametros(aplicados.value), agrupamiento })
    const url = URL.createObjectURL(respuesta.data)
    const enlace = document.createElement('a')
    enlace.href = url
    enlace.download = `${indicadores ? 'indicadores' : 'reporte'}-${agrupamiento ?? 'totales'}.csv`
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
    <SurfacePanel as="form" novalidate @submit.prevent="consultar">
      <fieldset :disabled="cargando || exportando" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <legend class="mb-4 font-semibold">Filtros de reportes</legend>
        <div class="campo"><Label for="desde">Desde</Label><Input id="desde" v-model="desde" class="control" type="date" required :aria-invalid="!!errores.fecha_desde" aria-describedby="error-desde" /><p id="error-desde" class="error-campo">{{ errores.fecha_desde }}</p></div>
        <div class="campo"><Label for="hasta">Hasta</Label><Input id="hasta" v-model="hasta" class="control" type="date" required :aria-invalid="!!errores.fecha_hasta" aria-describedby="error-hasta" /><p id="error-hasta" class="error-campo">{{ errores.fecha_hasta }}</p></div>
        <div class="campo"><Label for="sector">Sector</Label><NativeSelect id="sector" v-model="sector" class="control"><NativeSelectOption value="">Todos los sectores</NativeSelectOption><NativeSelectOption v-for="opcion in sectores" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</NativeSelectOption></NativeSelect></div>
        <div class="campo"><Label for="comida">Comida</Label><NativeSelect id="comida" v-model="comida" class="control"><NativeSelectOption value="">Todas las comidas</NativeSelectOption><NativeSelectOption v-for="opcion in comidas" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</NativeSelectOption></NativeSelect></div>
        <div class="campo"><Label for="menu">Tipo de menú</Label><NativeSelect id="menu" v-model="menu" class="control"><NativeSelectOption value="">Todos los menús</NativeSelectOption><NativeSelectOption v-for="opcion in menus" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</NativeSelectOption></NativeSelect></div>
        <div class="campo"><Label for="periodo">Evolución agrupada por</Label><NativeSelect id="periodo" v-model="periodo" class="control"><NativeSelectOption value="dia">Día</NativeSelectOption><NativeSelectOption value="semana">Semana (desde el lunes)</NativeSelectOption><NativeSelectOption value="mes">Mes (desde el día 1)</NativeSelectOption></NativeSelect></div>
        <div class="campo"><Label for="estado">Estado del pedido</Label><NativeSelect id="estado" v-model="estado" class="control" :aria-invalid="!!errores.estado" aria-describedby="error-estado"><NativeSelectOption value="">Todos los estados</NativeSelectOption><NativeSelectOption value="confirmado">Confirmado</NativeSelectOption><NativeSelectOption value="autorizado">Autorizado</NativeSelectOption><NativeSelectOption value="rechazado">Rechazado</NativeSelectOption></NativeSelect><p id="error-estado" class="error-campo">{{ errores.estado }}</p></div>
        <div class="campo"><Label for="condicion">Condición</Label><NativeSelect id="condicion" v-model="condicion" class="control" :aria-invalid="!!errores.condicion" aria-describedby="error-condicion"><NativeSelectOption value="todas">Todas (incluye sin condición)</NativeSelectOption><NativeSelectOption value="regular">Regular</NativeSelectOption><NativeSelectOption value="excepcion">Excepción</NativeSelectOption></NativeSelect><p id="error-condicion" class="error-campo">{{ errores.condicion }}</p></div>
        <div class="campo"><Label for="agrupamiento">Agrupar indicadores por</Label><NativeSelect id="agrupamiento" v-model="agrupamiento" class="control" :aria-invalid="!!errores.agrupamiento" aria-describedby="error-agrupamiento"><NativeSelectOption v-for="opcion in agrupamientos" :key="opcion.valor" :value="opcion.valor">{{ opcion.etiqueta }}</NativeSelectOption></NativeSelect><p id="error-agrupamiento" class="error-campo">{{ errores.agrupamiento }}</p></div>
        <div class="flex flex-wrap gap-3 sm:col-span-2 lg:col-span-3">
          <Button variant="blue" size="touch" type="submit">{{ cargando ? 'Aplicando…' : 'Aplicar filtros' }}</Button>
          <Button type="button" size="touch" variant="outline" @click="borrarFiltros">Borrar filtros</Button>
        </div>
      </fieldset>
    </SurfacePanel>
    <p v-if="hayCambios" role="status">Hay cambios sin aplicar. Los gráficos y las exportaciones muestran la última consulta.</p>
    <p v-if="datos && aplicados" class="muted">Período aplicado: {{ formatearFecha(aplicados.desde) }} al {{ formatearFecha(aplicados.hasta) }}.</p>
    <SurfacePanel v-if="error" as="div" class="alerta" role="alert"><p>{{ error }}</p><Button variant="outline" size="touch" :disabled="cargando" @click="consultar">Reintentar</Button></SurfacePanel>
    <SurfacePanel v-if="errorExportacion && ultimaExportacion" as="div" ref="avisoExportacion" class="alerta alerta--error" role="alert" tabindex="-1">
      <p class="error">{{ errorExportacion }}</p>
      <Button type="button" variant="outline" size="touch" class="mt-3" :disabled="exportando || cargando" @click="descargar(ultimaExportacion.agrupamiento, ultimaExportacion.indicadores)">Reintentar exportación</Button>
    </SurfacePanel>
    <p v-if="exportando" role="status">Generando archivo CSV…</p>
    <CargandoIndicador v-if="cargando" texto="Cargando gráficos…" />
    <template v-if="datos">
      <IndicadoresReporte :datos="datos.indicadores" :agrupamiento="nombreAgrupamiento" :exportando="exportando || cargando" @exportar="descargar(aplicados?.agrupamiento, true)" />
      <div v-if="conDatos" class="grid min-w-0 gap-6 xl:grid-cols-2">
        <GraficoReporte titulo="Pedidas, autorizadas y entregadas" dimension="Período" :filas="datos.total" tipo="doughnut" :exportando="exportando || cargando" @exportar="descargar()" />
        <GraficoReporte titulo="Evolución temporal" dimension="Inicio del período" :filas="datos.tiempo" tipo="line" :exportando="exportando || cargando" @exportar="descargar(aplicados?.periodo)" />
        <GraficoReporte titulo="Distribución por sector" dimension="Sector" :filas="datos.sector" :exportando="exportando || cargando" @exportar="descargar('sector')" />
        <GraficoReporte titulo="Distribución por tipo de menú" dimension="Tipo de menú" :filas="datos.menu" :exportando="exportando || cargando" @exportar="descargar('tipo_menu')" />
      </div>
      <EstadoVacio v-else titulo="No hay comidas para estos filtros" descripcion="Probá otro período o modificá los filtros para consultar los gráficos." />
    </template>
    <p v-else-if="!error && !cargando" role="status">Seleccioná los filtros y pulsá Aplicar filtros.</p>
  </section>
</template>

<style scoped>
.muted { color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.error { color: var(--color-error); }
.campo { display: grid; align-content: start; gap: 8px; min-width: 0; }
.control { width: 100%; min-height: 48px; border-color: var(--color-piedra); }
input.control { background-color: var(--color-input); }
.control :deep([data-slot='native-select']) { min-height: 48px; border-color: var(--color-piedra); border-radius: var(--radius-inputs); background-color: var(--color-input); color: var(--color-tinta); }
.error-campo { min-height: 1em; margin: 0; color: var(--color-error); font-size: var(--text-body-sm); }
.alerta { display: grid; justify-items: start; gap: 12px; }
.alerta p { margin: 0; }
.alerta--error { border-color: var(--color-error); }
fieldset { border: 0; padding: 0; }
legend { font-weight: 700; }
</style>
