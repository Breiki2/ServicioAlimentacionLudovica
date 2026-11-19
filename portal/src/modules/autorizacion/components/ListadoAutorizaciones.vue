<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { parseDate, type DateValue } from '@internationalized/date'
import { CalendarRoot } from 'reka-ui'
import { ChevronLeftIcon, ChevronRightIcon, LockIcon } from '@lucide/vue'
import { RouterLink } from 'vue-router'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import SurfacePanel from '@/components/SurfacePanel.vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
import BusquedaPersonas from './BusquedaPersonas.vue'
import EstadoPedido from './EstadoPedido.vue'
import TotalesPeriodo from './TotalesPeriodo.vue'
import { Button } from '@/components/ui/button'
import {
  CalendarCell,
  CalendarCellTrigger,
  CalendarGrid,
  CalendarGridBody,
  CalendarGridHead,
  CalendarGridRow,
  CalendarHeadCell,
  CalendarHeader,
  CalendarHeading,
  CalendarNextButton,
  CalendarPrevButton,
} from '@/components/ui/calendar'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import {
  listarFechasConPedidos,
  listarPedidos,
  listarTiposComida,
  listarTiposMenu,
  listarTodosLosSectores,
} from '../services/autorizacionService'
import {
  diasDelCalendario,
  formatearFecha,
  periodoVecino,
  rangoDeVista,
  sumarDias,
  type Vista,
} from '../periodos'

interface Cantidades { pendientes: number; autorizados: number; rechazados: number }
interface Opcion { id: number; nombre: string }
interface PedidoListado {
  id: number
  fecha_pedido: string
  solo_lectura: boolean
  sector: Opcion
  comidas: (Opcion & { cantidad: number })[]
  estado: Opcion
  persona_referencia: { nombre: string; apellido: string; dni: number }
  cantidades_pedidas: { total: number }
  cantidades_autorizadas: { total: number; pendientes: number } | null
}

// La API admite hasta 366 días: se pide una ventana de un año alrededor de la fecha.
// shortcut: Anterior/Siguiente no ven pedidos fuera de la ventana; si hace falta, recargarla al llegar al borde.
const DIAS_ANTES = 182
const DIAS_DESPUES = 183

const hoy = ref(new Date().toLocaleDateString('sv')) // se reemplaza por la fecha del servidor
const vista = ref<Vista>('diaria')
const fecha = ref(hoy.value)
const mesCalendario = ref(hoy.value)
const dias = ref<Record<string, Cantidades>>({})
const ventana = ref<{ desde: string; hasta: string } | null>(null)
const fechasCargando = ref(false)
const fechasError = ref(false)
const pedidos = ref<PedidoListado[]>([])
const pagina = ref(1)
const totalPaginas = ref(1)
const total = ref(0)
const pedidosCargando = ref(false)
const pedidosError = ref(false)
const sectores = ref<(Opcion & { activo: boolean })[]>([])
const comidas = ref<Opcion[]>([])
const menus = ref<Opcion[]>([])
const catalogosCargando = ref(false)
const catalogosError = ref(false)
const FILTROS_INICIALES = { sector: 'todos', comida: 'todos', menu: 'todos', condicion: 'todas', estado: 'todos' }
const filtros = ref({ ...FILTROS_INICIALES })
const PERSONA_INICIAL = { dni: '', nombre: '', apellido: '' }
const busqueda = ref({ ...PERSONA_INICIAL })
const personaBuscada = ref({ ...PERSONA_INICIAL })
const orden = ref('nombre')
const direccion = ref('asc')
let consultaFechas = 0
let consultaPedidos = 0

const filtrosActivos = computed(() =>
  (Object.keys(FILTROS_INICIALES) as (keyof typeof FILTROS_INICIALES)[]).some(
    (campo) => filtros.value[campo] !== FILTROS_INICIALES[campo],
  ) || Object.values(personaBuscada.value).some(Boolean),
)
const parametrosFiltros = computed(() => {
  const { sector, comida, menu, condicion, estado } = filtros.value
  return {
    sector_id: sector === 'todos' ? undefined : Number(sector),
    tipo_comida_id: comida === 'todos' ? undefined : Number(comida),
    tipo_menu_id: menu === 'todos' ? undefined : Number(menu),
    condicion: condicion === 'todas' ? undefined : condicion,
    estado: estado === 'todos' ? undefined : estado,
    dni: personaBuscada.value.dni || undefined,
    nombre: personaBuscada.value.nombre || undefined,
    apellido: personaBuscada.value.apellido || undefined,
  }
})

// Sin filtro de estado, el listado muestra pendientes y autorizados: un día solo con rechazados no se navega.
function tieneDatos(dia: string): boolean {
  const cantidades = dias.value[dia]
  if (!cantidades) return false
  switch (filtros.value.estado) {
    case 'confirmado': return cantidades.pendientes > 0
    case 'autorizado': return cantidades.autorizados > 0
    case 'rechazado': return cantidades.rechazados > 0
    default: return cantidades.pendientes + cantidades.autorizados > 0
  }
}

const conDatos = computed(() => Object.keys(dias.value).filter(tieneDatos).sort())
const rango = computed(() => rangoDeVista(vista.value, fecha.value))
const periodoAnterior = computed(() => rango.value.hasta < hoy.value)
const anterior = computed(() => periodoVecino(conDatos.value, vista.value, fecha.value, -1))
const siguiente = computed(() => periodoVecino(conDatos.value, vista.value, fecha.value, 1))
// El calendario de shadcn-vue trabaja con DateValue; la API y el resto del módulo, con texto ISO.
const fechaCalendario = computed(() => parseDate(fecha.value))
const mesVisible = computed<DateValue>({
  get: () => parseDate(mesCalendario.value),
  set: (valor) => {
    mesCalendario.value = valor.toString()
    void asegurarVentana(mesCalendario.value)
  },
})
const tituloPeriodo = computed(() =>
  vista.value === 'diaria'
    ? formatearFecha(fecha.value)
    : `Semana del ${formatearFecha(rango.value.desde)} al ${formatearFecha(rango.value.hasta)}`,
)
const resumenPeriodo = computed(() => {
  const suma: Cantidades = { pendientes: 0, autorizados: 0, rechazados: 0 }
  for (const [dia, cantidades] of Object.entries(dias.value)) {
    if (dia < rango.value.desde || dia > rango.value.hasta) continue
    suma.pendientes += cantidades.pendientes
    suma.autorizados += cantidades.autorizados
    suma.rechazados += cantidades.rechazados
  }
  return suma
})

async function cargarFechas(centro: string) {
  const actual = ++consultaFechas
  const pedida = { desde: sumarDias(centro, -DIAS_ANTES), hasta: sumarDias(centro, DIAS_DESPUES) }
  fechasCargando.value = true
  fechasError.value = false
  try {
    const respuesta = await listarFechasConPedidos({
      ...parametrosFiltros.value,
      fecha_desde: pedida.desde,
      fecha_hasta: pedida.hasta,
    })
    if (actual !== consultaFechas) return
    hoy.value = respuesta.data.hoy
    dias.value = Object.fromEntries(
      (respuesta.data.fechas as ({ fecha: string } & Cantidades)[]).map(({ fecha: dia, ...cantidades }) => [dia, cantidades]),
    )
    ventana.value = pedida
  } catch {
    if (actual === consultaFechas) fechasError.value = true
  } finally {
    if (actual === consultaFechas) fechasCargando.value = false
  }
}

/** Vuelve a pedir las fechas si el mes visible del calendario quedó fuera de la ventana. */
async function asegurarVentana(mes: string) {
  const grilla = diasDelCalendario(mes)
  const desde = grilla[0]!.fecha
  const hasta = grilla[grilla.length - 1]!.fecha
  if (ventana.value && desde >= ventana.value.desde && hasta <= ventana.value.hasta) return
  await cargarFechas(mes)
}

async function cargarPedidos(nuevaPagina = 1) {
  const actual = ++consultaPedidos
  pedidosCargando.value = true
  pedidosError.value = false
  const periodo = vista.value === 'diaria'
    ? { fecha: fecha.value }
    : { fecha_desde: rango.value.desde, fecha_hasta: rango.value.hasta }
  try {
    const respuesta = await listarPedidos({
      ...parametrosFiltros.value, ...periodo, orden: orden.value, direccion: direccion.value, page: nuevaPagina,
    })
    if (actual !== consultaPedidos) return
    pedidos.value = respuesta.data.pedidos
    pagina.value = respuesta.data.paginacion.pagina
    totalPaginas.value = respuesta.data.paginacion.total_paginas
    total.value = respuesta.data.paginacion.total
  } catch {
    if (actual === consultaPedidos) pedidosError.value = true
  } finally {
    if (actual === consultaPedidos) pedidosCargando.value = false
  }
}

async function cargarCatalogos() {
  catalogosCargando.value = true
  catalogosError.value = false
  try {
    const [todosLosSectores, tiposComida, tiposMenu] = await Promise.all([
      listarTodosLosSectores(),
      listarTiposComida(),
      listarTiposMenu(),
    ])
    sectores.value = todosLosSectores
    comidas.value = tiposComida.data
    menus.value = tiposMenu.data
  } catch {
    catalogosError.value = true
  } finally {
    catalogosCargando.value = false
  }
}

/** Los filtros cambian tanto los días marcados como el listado. */
function aplicarFiltros() {
  void cargarFechas(mesCalendario.value)
  void cargarPedidos(1)
}

function limpiarFiltros() {
  filtros.value = { ...FILTROS_INICIALES }
  busqueda.value = { ...PERSONA_INICIAL }
  personaBuscada.value = { ...PERSONA_INICIAL }
  aplicarFiltros()
}

function buscarPersonas() {
  personaBuscada.value = {
    dni: busqueda.value.dni.trim(),
    nombre: busqueda.value.nombre.trim(),
    apellido: busqueda.value.apellido.trim(),
  }
  aplicarFiltros()
}

function irA(nueva: string | null) {
  if (!nueva) return
  fecha.value = nueva
  if (nueva.slice(0, 7) !== mesCalendario.value.slice(0, 7)) {
    mesCalendario.value = nueva
    void asegurarVentana(nueva)
  }
  void cargarPedidos(1)
}

function cambiarVista(nueva: Vista) {
  if (vista.value === nueva) return
  vista.value = nueva
  void cargarPedidos(1)
}

function elegirDia(valor: DateValue | undefined) {
  if (valor) irA(valor.toString())
}

/** Solo se eligen días con pedidos para revisar (y hoy, la pantalla inicial). */
function diaDeshabilitado(valor: DateValue): boolean {
  const dia = valor.toString()
  return !tieneDatos(dia) && dia !== hoy.value
}

function enPeriodo(dia: string): boolean {
  return dia >= rango.value.desde && dia <= rango.value.hasta
}

function etiquetaDia(dia: string): string {
  const cantidades = dias.value[dia]
  const base = formatearFecha(dia) + (dia === hoy.value ? ', hoy' : '')
  if (!cantidades) return `${base}, sin pedidos`
  if (!tieneDatos(dia)) return `${base}: sin pedidos para revisar, ${cantidades.rechazados} rechazados`
  return `${base}: ${cantidades.pendientes} pendientes, ${cantidades.autorizados} autorizados, ${cantidades.rechazados} rechazados`
}

function esPendiente(pedido: PedidoListado): boolean {
  return pedido.estado.nombre.trim().toLowerCase() === 'confirmado'
}

onMounted(async () => {
  void cargarCatalogos()
  await cargarFechas(hoy.value)
  // La fecha inicial es la del servidor: los pedidos pendientes del día.
  fecha.value = hoy.value
  mesCalendario.value = hoy.value
  await cargarPedidos(1)
})
</script>

<template>
  <SurfacePanel class="panel" aria-labelledby="titulo-listado">
    <header class="cabecera">
      <h2 id="titulo-listado">Pedidos para revisar</h2>
      <div class="vistas" role="group" aria-label="Vista del período">
        <Button
          v-for="opcion in (['diaria', 'semanal'] as const)"
          :key="opcion"
          :variant="vista === opcion ? 'blue' : 'outline'"
          class="control-tactil"
          type="button"
          :aria-pressed="vista === opcion"
          @click="cambiarVista(opcion)"
        >
          {{ opcion === 'diaria' ? 'Diaria' : 'Semanal' }}
        </Button>
      </div>
    </header>

    <fieldset class="filtros" :disabled="catalogosCargando">
      <legend class="visualmente-oculto">Filtros de pedidos</legend>
      <div class="campo">
        <Label for="filtro-sector">Sector</Label>
        <Select v-model="filtros.sector" :disabled="catalogosError" @update:model-value="aplicarFiltros">
          <SelectTrigger id="filtro-sector" class="control"><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value="todos">Todos los sectores</SelectItem>
            <SelectItem v-for="opcion in sectores" :key="opcion.id" :value="String(opcion.id)">
              {{ opcion.nombre }}{{ opcion.activo ? '' : ' (inactivo)' }}
            </SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div class="campo">
        <Label for="filtro-comida">Comida</Label>
        <Select v-model="filtros.comida" :disabled="catalogosError" @update:model-value="aplicarFiltros">
          <SelectTrigger id="filtro-comida" class="control"><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value="todos">Todas las comidas</SelectItem>
            <SelectItem v-for="opcion in comidas" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div class="campo">
        <Label for="filtro-menu">Tipo de menú</Label>
        <Select v-model="filtros.menu" :disabled="catalogosError" @update:model-value="aplicarFiltros">
          <SelectTrigger id="filtro-menu" class="control"><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value="todos">Todos los menús</SelectItem>
            <SelectItem v-for="opcion in menus" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div class="campo">
        <Label for="filtro-condicion">Condición</Label>
        <Select v-model="filtros.condicion" @update:model-value="aplicarFiltros">
          <SelectTrigger id="filtro-condicion" class="control"><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value="todas">Todas</SelectItem>
            <SelectItem value="regular">Regular</SelectItem>
            <SelectItem value="excepcion">Excepción</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div class="campo">
        <Label for="filtro-estado">Estado</Label>
        <Select v-model="filtros.estado" @update:model-value="aplicarFiltros">
          <SelectTrigger id="filtro-estado" class="control"><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value="todos">Pendientes y autorizados</SelectItem>
            <SelectItem value="confirmado">Pendientes</SelectItem>
            <SelectItem value="autorizado">Autorizados</SelectItem>
            <SelectItem value="rechazado">Rechazados</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <Button v-if="filtrosActivos" variant="outline" class="control-tactil filtros__limpiar" type="button" @click="limpiarFiltros">Limpiar filtros</Button>
    </fieldset>
    <form class="filtros" aria-label="Buscar pedidos por persona" @submit.prevent="buscarPersonas">
      <BusquedaPersonas v-model:dni="busqueda.dni" v-model:nombre="busqueda.nombre" v-model:apellido="busqueda.apellido" />
      <Button variant="blue" type="submit" size="touch">Buscar pedidos</Button>
    </form>
    <p v-if="catalogosError" class="aviso aviso--error" role="alert">
      No se pudieron cargar los sectores, comidas y menús para filtrar.
      <Button variant="blue" class="control-tactil" type="button" @click="cargarCatalogos">Reintentar</Button>
    </p>

    <div class="cuerpo">
      <aside class="calendario" aria-labelledby="titulo-calendario">
        <h3 id="titulo-calendario">Calendario de pedidos</h3>
        <!-- El calendario no se desmonta al recargar para no perder el foco de Mes anterior/siguiente. -->
        <CargandoIndicador v-if="fechasCargando" texto="Cargando días con pedidos…" />
        <p v-if="fechasError" class="aviso aviso--error" role="alert">
          No se pudieron cargar los días con pedidos.
          <Button variant="blue" class="control-tactil" type="button" @click="cargarFechas(mesCalendario)">Reintentar</Button>
        </p>
        <template v-else>
          <!-- Composición de las primitivas de shadcn-vue: la celda muestra los pendientes del día. -->
          <CalendarRoot
            v-slot="{ grid, weekDays }"
            v-model:placeholder="mesVisible"
            :model-value="fechaCalendario"
            locale="es-AR"
            :week-starts-on="1"
            fixed-weeks
            prevent-deselect
            :is-date-disabled="diaDeshabilitado"
            class="calendario__raiz"
            @update:model-value="elegirDia"
          >
            <CalendarHeader class="calendario__cabecera">
              <CalendarPrevButton class="size-12 bg-background opacity-100 dark:bg-input/30" aria-label="Mes anterior" />
              <CalendarHeading class="calendario__mes" />
              <CalendarNextButton class="size-12 bg-background opacity-100 dark:bg-input/30" aria-label="Mes siguiente" />
            </CalendarHeader>
            <CalendarGrid v-for="mes in grid" :key="mes.value.toString()" class="calendario__grilla">
              <CalendarGridHead>
                <CalendarGridRow class="calendario__fila">
                  <CalendarHeadCell v-for="nombre in weekDays" :key="nombre" class="calendario__dia-semana">{{ nombre }}</CalendarHeadCell>
                </CalendarGridRow>
              </CalendarGridHead>
              <CalendarGridBody>
                <CalendarGridRow v-for="(semana, indice) in mes.rows" :key="indice" class="calendario__fila">
                  <CalendarCell v-for="dia in semana" :key="dia.toString()" :date="dia" class="calendario__celda">
                    <CalendarCellTrigger
                      :day="dia"
                      :month="mes.value"
                      class="calendario__dia size-auto"
                      :class="{
                        'calendario__dia--datos': tieneDatos(dia.toString()),
                        'calendario__dia--periodo': enPeriodo(dia.toString()),
                      }"
                      :aria-label="etiquetaDia(dia.toString())"
                      :tabindex="diaDeshabilitado(dia) ? -1 : undefined"
                    >
                      <span>{{ dia.day }}</span>
                      <span v-if="tieneDatos(dia.toString()) && dias[dia.toString()]?.pendientes" class="calendario__pendientes" aria-hidden="true">{{ dias[dia.toString()]!.pendientes }}</span>
                      <span v-else-if="tieneDatos(dia.toString())" class="calendario__punto" aria-hidden="true"></span>
                    </CalendarCellTrigger>
                  </CalendarCell>
                </CalendarGridRow>
              </CalendarGridBody>
            </CalendarGrid>
          </CalendarRoot>
          <p class="calendario__leyenda">
            <span class="calendario__pendientes" aria-hidden="true">N</span> pedidos pendientes ·
            <span class="calendario__punto" aria-hidden="true"></span> días con pedidos revisados
          </p>
        </template>
      </aside>

      <div class="periodo">
        <nav class="navegacion" aria-label="Navegar entre períodos con pedidos">
          <Button variant="outline" class="control-tactil" type="button" :disabled="!anterior" @click="irA(anterior)">
            <ChevronLeftIcon aria-hidden="true" /> Anterior
          </Button>
          <p class="navegacion__titulo" aria-live="polite">{{ tituloPeriodo }}</p>
          <Button variant="outline" class="control-tactil" type="button" :disabled="!siguiente" @click="irA(siguiente)">
            Siguiente <ChevronRightIcon aria-hidden="true" />
          </Button>
        </nav>
        <Button v-if="fecha !== hoy" variant="link" type="button" class="ir-hoy" @click="irA(hoy)">Ir a hoy</Button>

        <p v-if="periodoAnterior" class="aviso aviso--lectura" role="note">
          <LockIcon aria-hidden="true" /> Período anterior: solo lectura. No se pueden autorizar ni rechazar estos pedidos.
        </p>

        <dl class="resumen">
          <div class="resumen__item resumen__item--pendiente"><dt>Pendientes</dt><dd>{{ resumenPeriodo.pendientes }}</dd></div>
          <div class="resumen__item"><dt>Autorizados</dt><dd>{{ resumenPeriodo.autorizados }}</dd></div>
          <div class="resumen__item"><dt>Rechazados</dt><dd>{{ resumenPeriodo.rechazados }}</dd></div>
        </dl>

        <div class="orden">
            <div class="campo">
              <Label for="orden-pedidos">Ordenar pedidos por</Label>
              <Select v-model="orden" @update:model-value="cargarPedidos(1)">
                <SelectTrigger id="orden-pedidos" class="control"><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="nombre">Nombre y apellido</SelectItem>
                  <SelectItem value="apellido">Apellido y nombre</SelectItem>
                  <SelectItem value="dni">DNI</SelectItem>
                  <SelectItem value="fecha">Fecha de entrega</SelectItem>
                  <SelectItem value="sector">Sector</SelectItem>
                  <SelectItem value="estado">Estado</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div class="campo">
              <Label for="direccion-pedidos">Dirección</Label>
              <Select v-model="direccion" @update:model-value="cargarPedidos(1)">
                <SelectTrigger id="direccion-pedidos" class="control"><SelectValue /></SelectTrigger>
                <SelectContent><SelectItem value="asc">Ascendente</SelectItem><SelectItem value="desc">Descendente</SelectItem></SelectContent>
              </Select>
            </div>
        </div>

        <CargandoIndicador v-if="pedidosCargando" texto="Cargando pedidos…" />
        <p v-else-if="pedidosError" class="aviso aviso--error" role="alert">
          No se pudieron cargar los pedidos.
          <Button variant="blue" class="control-tactil" type="button" @click="cargarPedidos(pagina)">Reintentar</Button>
        </p>
        <EstadoVacio
          v-else-if="!pedidos.length && filtrosActivos"
          titulo="No hay pedidos que coincidan con los filtros"
          :descripcion="anterior || siguiente ? 'Probá otro período con Anterior o Siguiente, o cambiá los filtros.' : 'Cambiá o limpiá los filtros para ver más pedidos.'"
        >
          <Button variant="outline" class="control-tactil" type="button" @click="limpiarFiltros">Limpiar filtros</Button>
        </EstadoVacio>
        <EstadoVacio
          v-else-if="!pedidos.length"
          titulo="No hay pedidos pendientes ni autorizados en este período"
          :descripcion="anterior || siguiente ? 'Usá Anterior o Siguiente para ir a un período con pedidos.' : 'Todavía no hay pedidos registrados.'"
        />
        <template v-else>
          <div class="pedidos-lista" role="region" aria-label="Resultados de pedidos" tabindex="0">
            <div class="cabecera-listado">
              <h3>Pedidos del período</h3>
              <span>{{ total }} {{ total === 1 ? 'pedido' : 'pedidos' }}</span>
            </div>
            <table class="tabla-pedidos" role="table">
              <caption class="visualmente-oculto">Cada pedido puede incluir a más de una persona.</caption>
              <thead role="rowgroup">
                <tr role="row"><th scope="col">Fecha de entrega</th><th scope="col">Sector</th><th scope="col">Persona de referencia</th><th scope="col">Estado</th><th scope="col" class="columna-viandas">Viandas pedidas</th><th scope="col"><span class="visualmente-oculto">Acción</span></th></tr>
              </thead>
              <tbody role="rowgroup">
                <tr v-for="pedido in pedidos" :key="pedido.id" role="row" :class="{ 'pedido-pendiente': esPendiente(pedido) }">
                  <td class="fecha-pedido" role="cell">
                    <time :datetime="pedido.fecha_pedido">{{ formatearFecha(pedido.fecha_pedido) }}</time>
                  </td>
                  <th scope="row" class="sector-pedido" role="rowheader">{{ pedido.sector.nombre }}</th>
                  <td class="persona-pedido" role="cell">
                    <strong>{{ pedido.persona_referencia.nombre }} {{ pedido.persona_referencia.apellido }}</strong>
                    <span>DNI {{ pedido.persona_referencia.dni }}</span>
                  </td>
                  <td class="estado-pedido" role="cell"><EstadoPedido :estado="pedido.estado.nombre" :solo-lectura="pedido.solo_lectura" :sin-autorizadas="pedido.cantidades_autorizadas?.total === 0 && pedido.cantidades_autorizadas.pendientes === 0" /></td>
                  <td class="columna-viandas" role="cell">
                    <strong class="cantidad-viandas">{{ pedido.cantidades_pedidas.total }}</strong>
                    <span class="viandas-movil" aria-hidden="true">viandas pedidas</span>
                  </td>
                  <td class="accion-pedido" role="cell">
                    <Button as-child :variant="esPendiente(pedido) && !pedido.solo_lectura ? 'blue' : 'outline'" size="touch">
                      <RouterLink
                        :to="{ name: 'autorizacion-detalle', params: { id: pedido.id } }"
                        :aria-label="`${esPendiente(pedido) && !pedido.solo_lectura ? 'Revisar el pedido' : 'Ver detalle del pedido'} de ${pedido.sector.nombre} del ${formatearFecha(pedido.fecha_pedido)}`"
                      >{{ esPendiente(pedido) && !pedido.solo_lectura ? 'Revisar' : 'Ver detalle' }}</RouterLink>
                    </Button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <nav v-if="totalPaginas > 1" class="paginacion" aria-label="Páginas de pedidos">
            <Button variant="outline" class="control-tactil" type="button" :disabled="pagina <= 1" @click="cargarPedidos(pagina - 1)">Anterior</Button>
            <span>Página {{ pagina }} de {{ totalPaginas }}</span>
            <Button variant="outline" class="control-tactil" type="button" :disabled="pagina >= totalPaginas" @click="cargarPedidos(pagina + 1)">Siguiente</Button>
          </nav>
        </template>
      </div>
    </div>

    <TotalesPeriodo
      :desde="rango.desde"
      :hasta="rango.hasta"
      :sector-id="parametrosFiltros.sector_id"
      :tipo-comida-id="parametrosFiltros.tipo_comida_id"
      :tipo-menu-id="parametrosFiltros.tipo_menu_id"
      :sectores="sectores"
      :comidas="comidas"
      :menus="menus"
    />
  </SurfacePanel>
</template>

<style scoped>
.filtros .control { background-color: var(--color-input); }
.panel { background: var(--color-brote); }
.cabecera { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }
.cabecera h2 { margin: 0; }
.vistas { display: flex; gap: 8px; }
.control-tactil { min-height: 48px; min-width: 48px; }
.filtros { display: flex; flex-wrap: wrap; align-items: end; gap: 14px; margin: 0; padding: 20px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-brote); min-width: 0; }
.campo { display: grid; gap: 8px; flex: 1 1 170px; min-width: 0; }
/* El trigger de shadcn no corta el texto (whitespace-nowrap): sin esto invade el control vecino. */
.control { width: 100%; min-width: 0; min-height: 48px; overflow: hidden; border-color: var(--color-piedra); }
.control :deep([data-slot='select-value']) { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.filtros__limpiar { flex: 0 0 auto; align-self: flex-end; }
.cuerpo { display: grid; grid-template-columns: minmax(260px, 320px) minmax(0, 1fr); gap: 24px; align-items: start; }

.calendario { display: grid; gap: 12px; width: 100%; max-width: 420px; padding: 20px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-brote); }
.calendario h3 { margin: 0; font-size: var(--text-subheading); }
/* Ajustes sobre las primitivas de shadcn-vue: estados por los data-* de reka-ui y celdas táctiles de 48 px. */
.calendario__raiz { display: grid; gap: 8px; }
.calendario__cabecera { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 0; }
.calendario__mes { margin: 0; font-size: var(--text-subheading); font-weight: 700; }
.calendario__mes::first-letter { text-transform: uppercase; }
.calendario__grilla { width: 100%; }
.calendario__fila { gap: 2px; margin-top: 2px; }
.calendario__celda { flex: 1 1 0; min-width: 0; }
.calendario__dia-semana { flex: 1 1 0; text-align: center; font-size: var(--text-caption); color: var(--color-musgo-gris); text-transform: capitalize; }
.calendario__dia {
  display: grid; place-items: center; gap: 2px; width: 100%; min-height: 48px; padding: 4px 0;
  border: 1px solid transparent; border-radius: 8px; background: none; color: var(--color-tinta); cursor: pointer;
}
.calendario__dia[data-disabled] { color: var(--color-piedra); opacity: 1; cursor: default; }
.calendario__dia[data-outside-view] { opacity: 0.55; }
.calendario__dia--datos { background: var(--color-niebla-menta); font-weight: 700; }
.calendario__dia--periodo { border-color: var(--color-ludovica); }
.calendario__dia[data-selected] { background: var(--color-ludovica); color: var(--color-hueso); }
.calendario__dia[data-today] span:first-child { text-decoration: underline; text-underline-offset: 3px; }
.calendario__dia:focus-visible { outline: 3px solid var(--color-menta); outline-offset: 1px; }
.calendario__pendientes {
  display: inline-grid; place-items: center; min-width: 18px; height: 18px; padding: 0 4px;
  border-radius: var(--radius-pills); background: var(--color-ambar); color: var(--color-pino);
  font-size: var(--text-caption); font-weight: 700;
}
.calendario__punto { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--color-ludovica); }
.calendario__leyenda { margin: 0; font-size: var(--text-caption); color: var(--color-musgo-gris); }

.periodo { display: grid; gap: 16px; min-width: 0; }
.navegacion { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.navegacion__titulo { margin: 0; font-weight: 700; text-align: center; }
.ir-hoy { justify-self: start; min-height: 48px; padding-inline: 0; }
.aviso { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0; padding: 12px 16px; border-radius: 10px; }
.aviso svg { width: 18px; height: 18px; }
.aviso--lectura { background: var(--color-rocio); color: var(--color-bosque); }
.aviso--error { color: var(--color-error); }

.resumen { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin: 0; }
.resumen__item { background: var(--color-brote); padding: 12px; border: 1px solid var(--color-plata); border-radius: 10px; }
.resumen__item dt { font-size: var(--text-body-sm); color: var(--color-musgo-gris); }
.resumen__item dd { margin: 0; font-size: var(--text-heading-sm); font-weight: 700; }
.resumen__item--pendiente { border-color: var(--color-warning); }

.orden { display: flex; flex-wrap: wrap; gap: 12px; }
.orden .campo { max-width: 260px; }
.pedidos-lista { min-width: 0; overflow-x: auto; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-input); }
.cabecera-listado { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; padding: 14px 16px; }
.cabecera-listado h3 { margin: 0; font-size: var(--text-subheading); }
.cabecera-listado span { color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.tabla-pedidos { width: 100%; text-align: left; }
.tabla-pedidos th, .tabla-pedidos td { padding: 12px; overflow-wrap: anywhere; }
.tabla-pedidos thead th { background: var(--color-rocio); color: var(--color-bosque); font-size: var(--text-caption); }
.tabla-pedidos tbody tr { border-top: 1px solid var(--color-plata); }
.tabla-pedidos tbody tr:nth-child(even) { background: color-mix(in srgb, var(--color-rocio) 38%, var(--color-input)); }
.tabla-pedidos tbody tr:hover,
.tabla-pedidos tbody tr:focus-within { background: var(--color-brote); }
.tabla-pedidos .pedido-pendiente > :first-child { box-shadow: inset 3px 0 var(--color-warning); }
.fecha-pedido { white-space: nowrap; font-size: var(--text-body-sm); font-variant-numeric: tabular-nums; }
.sector-pedido, .persona-pedido strong { font-weight: 650; }
.persona-pedido span, .viandas-movil { color: var(--color-musgo-gris); font-size: var(--text-caption); }
.persona-pedido span { display: block; }
.columna-viandas { text-align: center; }
.cantidad-viandas { display: inline-grid; min-width: 32px; padding: 5px 8px; border-radius: var(--radius-pills); background: var(--color-rocio); font-variant-numeric: tabular-nums; }
.viandas-movil { display: none; }
.accion-pedido { text-align: right; }
.paginacion { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; }

@media (max-width: 1024px) {
  .cuerpo { grid-template-columns: 1fr; }
  .calendario { max-width: 420px; }
}
@media (max-width: 767px) {
  .vistas { width: 100%; }
  .vistas > * { flex: 1 1 0; }
  /* El título del período va arriba y los botones debajo, para que no se aprieten. */
  .navegacion { display: grid; grid-template-columns: 1fr 1fr; }
  .navegacion__titulo { grid-column: 1 / -1; grid-row: 1; font-size: var(--text-body-sm); }
  .filtros__limpiar { width: 100%; }
  .resumen { gap: 8px; }
  .pedidos-lista { border: 0; background: transparent; }
  .cabecera-listado { padding: 0 0 12px; }
  .tabla-pedidos, .tabla-pedidos tbody { display: block; }
  .tabla-pedidos thead { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
  .tabla-pedidos tbody { display: grid; gap: 8px; }
  .tabla-pedidos tbody tr {
    display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; gap: 8px 12px;
    padding: 12px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-input);
  }
  .tabla-pedidos tbody tr.pedido-pendiente { border-inline-start: 3px solid var(--color-warning); }
  .tabla-pedidos tbody tr.pedido-pendiente > :first-child { box-shadow: none; }
  .tabla-pedidos td, .tabla-pedidos th { padding: 0; }
  .sector-pedido { grid-area: 1 / 1; }
  .fecha-pedido { grid-area: 1 / 2; text-align: right; }
  .persona-pedido, .estado-pedido { grid-column: 1 / -1; }
  .tabla-pedidos .columna-viandas { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 6px; text-align: left; }
  .viandas-movil { display: inline; }
}
</style>
