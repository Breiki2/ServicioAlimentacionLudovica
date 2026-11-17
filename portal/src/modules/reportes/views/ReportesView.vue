<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { ApiError } from '@/api/http'
import EstadoVacio from '@/components/EstadoVacio.vue'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import GraficoReporte from '../components/GraficoReporte.vue'
import { hayDatos, unirGrupos, type FilaGrafico } from '../datosGraficos'
import { listarTiposMenu, obtenerResumen } from '../services/reportesService'
import { listarTiposComida, listarTodosLosSectores } from '@/modules/autorizacion/services/autorizacionService'
import { formatearFecha } from '@/modules/autorizacion/periodos'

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
const periodo = ref('dia')
const sectores = ref<Opcion[]>([])
const comidas = ref<Opcion[]>([])
const menus = ref<Opcion[]>([])
const cargando = ref(false)
const catalogosListos = ref(false)
const error = ref('')
const errores = ref<Record<string, unknown>>({})
const datos = ref<{ total: FilaGrafico[]; sector: FilaGrafico[]; menu: FilaGrafico[]; tiempo: FilaGrafico[] } | null>(null)
const conDatos = computed(() => datos.value && hayDatos(datos.value.total))
const seleccion = computed(() => ({ desde: desde.value, hasta: hasta.value, sector: sector.value, comida: comida.value, menu: menu.value, periodo: periodo.value }))
const aplicados = ref<typeof seleccion.value | null>(null)
const hayCambios = computed(() => aplicados.value && (
  Object.keys(seleccion.value) as (keyof typeof seleccion.value)[]
).some((campo) => seleccion.value[campo] !== aplicados.value?.[campo]))

function borrarFiltros() {
  desde.value = desdeInicial
  hasta.value = hastaInicial
  sector.value = ''
  comida.value = ''
  menu.value = ''
  periodo.value = 'dia'
  consultar()
}

async function cargarCatalogos() {
  const [todos, tipos, tiposMenu] = await Promise.all([listarTodosLosSectores(), listarTiposComida(), listarTiposMenu()])
  sectores.value = todos
  comidas.value = tipos.data
  menus.value = tiposMenu.data
  catalogosListos.value = true
}

async function consultar() {
  if (cargando.value) return
  errores.value = {}
  if (!desde.value) errores.value.fecha_desde = 'Indicá la fecha desde.'
  if (!hasta.value) errores.value.fecha_hasta = 'Indicá la fecha hasta.'
  if (desde.value > hasta.value) errores.value.fecha_hasta = 'La fecha hasta no puede ser anterior a la fecha desde.'
  if (Object.keys(errores.value).length) return
  const nuevaSeleccion = { ...seleccion.value }
  cargando.value = true
  error.value = ''
  try {
    if (!catalogosListos.value) await cargarCatalogos()
    const filtros = { fecha_desde: desde.value, fecha_hasta: hasta.value, sector_id: sector.value || undefined, tipo_comida_id: comida.value || undefined, tipo_menu_id: menu.value || undefined }
    const resumir = async (agrupamiento: string) => {
      const params = { ...filtros, agrupamiento }
      const [pedidos, entregas] = await Promise.all([obtenerResumen('authorizations', params), obtenerResumen('deliveries', params)])
      return { pedidos: pedidos.data, entregas: entregas.data }
    }
    const [porSector, porMenu, temporal] = await Promise.all([resumir('sector'), resumir('tipo_menu'), resumir(periodo.value)])
    const nombre = (opciones: Opcion[], prefijo: string) => (id: string | number) => opciones.find((opcion) => opcion.id === Number(id))?.nombre ?? `${prefijo} ${id}`
    datos.value = {
      total: [{ etiqueta: 'Total del período', pedidas: porSector.pedidos.pedidas, autorizadas: porSector.pedidos.autorizadas, entregadas: porSector.entregas.entregadas }],
      sector: unirGrupos(porSector.pedidos, porSector.entregas, nombre(sectores.value, 'Sector')),
      menu: unirGrupos(porMenu.pedidos, porMenu.entregas, nombre(menus.value, 'Menú')),
      tiempo: unirGrupos(temporal.pedidos, temporal.entregas, (fecha) => formatearFecha(String(fecha))),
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
    <header><h1 id="titulo-modulo">Reportes y estadísticas</h1><p class="mt-2 text-muted-foreground">Evolución y distribución de comidas del período seleccionado.</p></header>
    <form class="rounded-xl border p-4 sm:p-6" @submit.prevent="consultar">
      <fieldset :disabled="cargando" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <legend class="mb-4 font-semibold">Filtros de los gráficos</legend>
        <div class="grid gap-2"><Label for="desde">Desde</Label><Input id="desde" v-model="desde" type="date" required :aria-invalid="!!errores.fecha_desde" aria-describedby="error-desde" /><p id="error-desde" class="text-sm text-destructive">{{ errores.fecha_desde }}</p></div>
        <div class="grid gap-2"><Label for="hasta">Hasta</Label><Input id="hasta" v-model="hasta" type="date" required :aria-invalid="!!errores.fecha_hasta" aria-describedby="error-hasta" /><p id="error-hasta" class="text-sm text-destructive">{{ errores.fecha_hasta }}</p></div>
        <div class="grid gap-2"><Label for="sector">Sector</Label><NativeSelect id="sector" v-model="sector" class="w-full"><NativeSelectOption value="">Todos los sectores</NativeSelectOption><NativeSelectOption v-for="opcion in sectores" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</NativeSelectOption></NativeSelect></div>
        <div class="grid gap-2"><Label for="comida">Comida</Label><NativeSelect id="comida" v-model="comida" class="w-full"><NativeSelectOption value="">Todas las comidas</NativeSelectOption><NativeSelectOption v-for="opcion in comidas" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</NativeSelectOption></NativeSelect></div>
        <div class="grid gap-2"><Label for="menu">Tipo de menú</Label><NativeSelect id="menu" v-model="menu" class="w-full"><NativeSelectOption value="">Todos los menús</NativeSelectOption><NativeSelectOption v-for="opcion in menus" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</NativeSelectOption></NativeSelect></div>
        <div class="grid gap-2"><Label for="periodo">Evolución agrupada por</Label><NativeSelect id="periodo" v-model="periodo" class="w-full"><NativeSelectOption value="dia">Día</NativeSelectOption><NativeSelectOption value="semana">Semana (desde el lunes)</NativeSelectOption><NativeSelectOption value="mes">Mes (desde el día 1)</NativeSelectOption></NativeSelect></div>
        <div class="flex flex-wrap gap-3 sm:col-span-2 lg:col-span-3">
          <Button type="submit">{{ cargando ? 'Aplicando…' : 'Aplicar filtros' }}</Button>
          <Button type="button" variant="outline" @click="borrarFiltros">Borrar filtros</Button>
        </div>
      </fieldset>
    </form>
    <p v-if="hayCambios" role="status">Hay cambios sin aplicar. Los gráficos muestran la última consulta.</p>
    <p v-if="datos && aplicados" class="text-sm text-muted-foreground">Período aplicado: {{ formatearFecha(aplicados.desde) }} al {{ formatearFecha(aplicados.hasta) }}.</p>
    <div v-if="error" role="alert" class="rounded-lg border p-4"><p>{{ error }}</p><Button class="mt-3" variant="outline" :disabled="cargando" @click="consultar">Reintentar</Button></div>
    <CargandoIndicador v-if="cargando" texto="Cargando gráficos…" />
    <template v-if="datos">
      <div v-if="conDatos" class="grid min-w-0 gap-6 xl:grid-cols-2">
        <GraficoReporte titulo="Pedidas, autorizadas y entregadas" dimension="Período" :filas="datos.total" tipo="doughnut" />
        <GraficoReporte titulo="Evolución temporal" dimension="Inicio del período" :filas="datos.tiempo" tipo="line" />
        <GraficoReporte titulo="Distribución por sector" dimension="Sector" :filas="datos.sector" />
        <GraficoReporte titulo="Distribución por tipo de menú" dimension="Tipo de menú" :filas="datos.menu" />
      </div>
      <EstadoVacio v-else titulo="No hay comidas para estos filtros" descripcion="Probá otro período o modificá los filtros para consultar los gráficos." />
    </template>
    <p v-else-if="!error && !cargando" role="status">Seleccioná los filtros y pulsá Aplicar filtros.</p>
  </section>
</template>
