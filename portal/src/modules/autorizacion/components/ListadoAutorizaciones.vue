<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { parseDate, type DateValue } from '@internationalized/date'
import { CalendarRoot } from 'reka-ui'
import { ChevronLeftIcon, ChevronRightIcon, LockIcon } from '@lucide/vue'
import { RouterLink } from 'vue-router'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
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
  cantidades_pedidas: { total: number; regulares: number; excepciones: number }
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
let consultaFechas = 0
let consultaPedidos = 0

const filtrosActivos = computed(() =>
  (Object.keys(FILTROS_INICIALES) as (keyof typeof FILTROS_INICIALES)[]).some(
    (campo) => filtros.value[campo] !== FILTROS_INICIALES[campo],
  ),
)
const parametrosFiltros = computed(() => {
  const { sector, comida, menu, condicion, estado } = filtros.value
  return {
    sector_id: sector === 'todos' ? undefined : Number(sector),
    tipo_comida_id: comida === 'todos' ? undefined : Number(comida),
    tipo_menu_id: menu === 'todos' ? undefined : Number(menu),
    condicion: condicion === 'todas' ? undefined : condicion,
    estado: estado === 'todos' ? undefined : estado,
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
    const respuesta = await listarPedidos({ ...parametrosFiltros.value, ...periodo, page: nuevaPagina })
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
  <section class="panel" aria-labelledby="titulo-listado">
    <header class="cabecera">
      <h2 id="titulo-listado">Pedidos para revisar</h2>
      <div class="vistas" role="group" aria-label="Vista del período">
        <Button
          v-for="opcion in (['diaria', 'semanal'] as const)"
          :key="opcion"
          :variant="vista === opcion ? 'default' : 'outline'"
          class="control-tactil"
          :class="{ 'vista--activa': vista === opcion }"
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
    <p v-if="catalogosError" class="aviso aviso--error" role="alert">
      No se pudieron cargar los sectores, comidas y menús para filtrar.
      <Button variant="outline" class="control-tactil" type="button" @click="cargarCatalogos">Reintentar</Button>
    </p>

    <div class="cuerpo">
      <aside class="calendario" aria-labelledby="titulo-calendario">
        <h3 id="titulo-calendario" class="visualmente-oculto">Calendario de días con pedidos</h3>
        <!-- El calendario no se desmonta al recargar para no perder el foco de Mes anterior/siguiente. -->
        <CargandoIndicador v-if="fechasCargando" texto="Cargando días con pedidos…" />
        <p v-if="fechasError" class="aviso aviso--error" role="alert">
          No se pudieron cargar los días con pedidos.
          <Button variant="outline" class="control-tactil" type="button" @click="cargarFechas(mesCalendario)">Reintentar</Button>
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
              <CalendarPrevButton class="size-12 opacity-100" aria-label="Mes anterior" />
              <CalendarHeading class="calendario__mes" />
              <CalendarNextButton class="size-12 opacity-100" aria-label="Mes siguiente" />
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

        <CargandoIndicador v-if="pedidosCargando" texto="Cargando pedidos…" />
        <p v-else-if="pedidosError" class="aviso aviso--error" role="alert">
          No se pudieron cargar los pedidos.
          <Button variant="outline" class="control-tactil" type="button" @click="cargarPedidos(pagina)">Reintentar</Button>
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
          <div class="tabla-contenedor">
          <table class="tabla">
            <caption class="visualmente-oculto">Pedidos de {{ tituloPeriodo }}</caption>
            <thead>
              <tr>
                <th scope="col">Fecha</th>
                <th scope="col">Sector</th>
                <th scope="col">Comidas</th>
                <th scope="col">Estado</th>
                <th scope="col">Pedidas</th>
                <th scope="col">Regulares</th>
                <th scope="col">Excepción</th>
                <th scope="col">Autorizadas</th>
                <th scope="col"><span class="visualmente-oculto">Acciones</span></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="pedido in pedidos" :key="pedido.id" :class="{ 'fila--pendiente': esPendiente(pedido) }">
                <td data-etiqueta="Fecha">{{ formatearFecha(pedido.fecha_pedido.slice(0, 10)) }}</td>
                <th scope="row" data-etiqueta="Sector">{{ pedido.sector.nombre }}</th>
                <td data-etiqueta="Comidas">
                  <ul class="comidas">
                    <li v-for="comida in pedido.comidas" :key="comida.id">{{ comida.nombre }} ({{ comida.cantidad }})</li>
                  </ul>
                </td>
                <td data-etiqueta="Estado">
                  <EstadoPedido :estado="pedido.estado.nombre" :solo-lectura="pedido.solo_lectura" />
                </td>
                <td data-etiqueta="Pedidas">{{ pedido.cantidades_pedidas.total }}</td>
                <td data-etiqueta="Regulares">{{ pedido.cantidades_pedidas.regulares }}</td>
                <td data-etiqueta="Excepción">
                  <span :class="{ excepcion: pedido.cantidades_pedidas.excepciones > 0 }">{{ pedido.cantidades_pedidas.excepciones }}</span>
                </td>
                <td data-etiqueta="Autorizadas">{{ pedido.cantidades_autorizadas ? pedido.cantidades_autorizadas.total : '—' }}</td>
                <td class="tabla__accion">
                  <RouterLink
                    class="revisar"
                    :to="{ name: 'autorizacion-detalle', params: { id: pedido.id } }"
                    :aria-label="`${pedido.solo_lectura ? 'Ver' : 'Revisar'} el pedido de ${pedido.sector.nombre} del ${formatearFecha(pedido.fecha_pedido.slice(0, 10))}`"
                  >
                    {{ pedido.solo_lectura ? 'Ver' : 'Revisar' }}
                  </RouterLink>
                </td>
              </tr>
            </tbody>
          </table>
          </div>
          <nav v-if="totalPaginas > 1" class="paginacion" aria-label="Páginas de pedidos">
            <Button variant="outline" class="control-tactil" type="button" :disabled="pagina <= 1" @click="cargarPedidos(pagina - 1)">Anterior</Button>
            <span>Página {{ pagina }} de {{ totalPaginas }} · {{ total }} pedidos</span>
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
  </section>
</template>

<style scoped>
.panel { display: grid; gap: 20px; padding: 24px; border: 1px solid var(--color-piedra); border-radius: 12px; }
.cabecera { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }
.cabecera h2 { margin: 0; }
.vistas { display: flex; gap: 8px; }
.control-tactil { min-height: 48px; min-width: 48px; }
.vista--activa { background: var(--color-ludovica); color: var(--color-hueso); }
.filtros { display: flex; flex-wrap: wrap; align-items: end; gap: 16px; margin: 0; padding: 0; border: 0; min-width: 0; }
.campo { display: grid; gap: 8px; flex: 1 1 170px; min-width: 0; }
/* El trigger de shadcn no corta el texto (whitespace-nowrap): sin esto invade el control vecino. */
.control { width: 100%; min-width: 0; min-height: 48px; overflow: hidden; border-color: var(--color-piedra); }
.control :deep([data-slot='select-value']) { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.filtros__limpiar { flex: 0 0 auto; align-self: flex-end; }
.excepcion { font-weight: 700; color: var(--color-error); }
.comidas { display: flex; flex-wrap: wrap; gap: 4px 12px; margin: 0; padding: 0; list-style: none; }
.cuerpo { display: grid; grid-template-columns: minmax(260px, 320px) 1fr; gap: 24px; align-items: start; }

.calendario { display: grid; gap: 12px; }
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
.resumen__item { padding: 12px; border: 1px solid var(--color-plata); border-radius: 10px; }
.resumen__item dt { font-size: var(--text-body-sm); color: var(--color-musgo-gris); }
.resumen__item dd { margin: 0; font-size: var(--text-heading-sm); font-weight: 700; }
.resumen__item--pendiente { border-color: var(--color-warning); }

.tabla-contenedor { overflow-x: auto; }
.tabla { width: 100%; border-collapse: collapse; }
.tabla th, .tabla td { padding: 12px 8px; border-bottom: 1px solid var(--color-plata); text-align: left; vertical-align: middle; }
.tabla thead th { font-size: var(--text-body-sm); color: var(--color-musgo-gris); }
.tabla tbody th { font-weight: 600; }
.fila--pendiente { background: var(--color-brote); }
.revisar {
  display: inline-flex; align-items: center; justify-content: center; min-height: 48px; min-width: 48px; padding: 0 16px;
  border: 1px solid var(--color-ludovica); border-radius: var(--radius-buttons); color: var(--color-ludovica); font-weight: 600; text-decoration: none;
}
.revisar:hover { background: var(--color-niebla-menta); }
.revisar:focus-visible { outline: 3px solid var(--color-menta); outline-offset: 2px; }
.paginacion { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; }

@media (max-width: 1024px) {
  .cuerpo { grid-template-columns: 1fr; }
  .calendario { max-width: 420px; }
}
@media (max-width: 767px) {
  .panel { padding: 16px; }
  .vistas { width: 100%; }
  .vistas > * { flex: 1 1 0; }
  /* El título del período va arriba y los botones debajo, para que no se aprieten. */
  .navegacion { display: grid; grid-template-columns: 1fr 1fr; }
  .navegacion__titulo { grid-column: 1 / -1; grid-row: 1; font-size: var(--text-body-sm); }
  .filtros__limpiar { width: 100%; }
  .resumen { gap: 8px; }
  /* La tabla pasa a tarjetas: cada celda muestra su encabezado. */
  .tabla thead { display: none; }
  .tabla tr { display: grid; gap: 4px; margin-bottom: 12px; padding: 12px; border: 1px solid var(--color-plata); border-radius: 10px; }
  .tabla tbody th, .tabla td { display: flex; gap: 8px; padding: 0; border: none; }
  .tabla tbody th::before, .tabla td::before { content: attr(data-etiqueta) ':'; min-width: 96px; font-weight: 400; color: var(--color-musgo-gris); }
  .tabla td[data-etiqueta='Estado'] { flex-wrap: wrap; }
  .tabla td.tabla__accion::before { content: none; }
  .tabla td.tabla__accion .revisar { width: 100%; }
}
</style>
