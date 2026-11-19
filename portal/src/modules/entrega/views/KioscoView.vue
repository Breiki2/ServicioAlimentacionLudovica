<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  CheckIcon,
  ChevronDownIcon,
  ChevronLeftIcon,
  ChevronRightIcon,
  ChevronUpIcon,
  CircleCheckIcon,
  ClockIcon,
  ListFilterIcon,
  LockIcon,
  RefreshCwIcon,
  RotateCcwIcon,
  SearchIcon,
  UsersIcon,
  XIcon,
} from '@lucide/vue'
import type { ApiError } from '@/api/http'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { useConfigStore } from '@/stores/config'
import { useKioscoRetiroStore } from '@/stores/kioscoRetiro'
import TecladoNumericoDni from '../components/TecladoNumericoDni.vue'
import {
  ETIQUETA_TURNO,
  HORARIOS_POR_DEFECTO,
  ORDEN_TURNOS,
  calcularTurnoPorHora,
  fechaServicioISO,
  normalizarClaveComida,
  sanearDni,
  sanearNombre,
  validarDniKiosco,
  type Opcion,
  type SolicitudAutorizada,
  type TurnoClave,
} from '../kiosco'
import {
  buscarComidasAutorizadas,
  listarSectores,
  listarTiposComida,
} from '../services/entregaService'

type ModoBusqueda = 'dni' | 'nombre' | 'sector'
type BusquedaActiva =
  | { tipo: 'dni'; valor: string }
  | { tipo: 'nombre'; valor: string }
  | { tipo: 'sector'; sectorId: number; sectorNombre: string }
  | null

interface TotalesComida {
  autorizadas: number
  entregadas: number
  pendientes: number
}

const configStore = useConfigStore()
const router = useRouter()
const retiroStore = useKioscoRetiroStore()

const ahoraRef = ref(new Date())
const horariosTurno = computed(
  () => configStore.configuracion?.horarios_comida ?? HORARIOS_POR_DEFECTO,
)

const turnoCalculado = ref<TurnoClave>(calcularTurnoPorHora(horariosTurno.value))
const turnoSeleccionado = ref<TurnoClave>(turnoCalculado.value)
const esTurnoOperable = computed(() => turnoSeleccionado.value === turnoCalculado.value)
const fechaServicio = computed(() => fechaServicioISO(horariosTurno.value, ahoraRef.value))
const fechaVisible = computed(() => fechaServicio.value.split('-').reverse().join('/'))

const sectores = ref<Opcion[]>([])
const tiposComida = ref<Opcion[]>([])
const solicitudesPagina = ref<SolicitudAutorizada[]>([])
const totalesTab = ref<TotalesComida>({ autorizadas: 0, entregadas: 0, pendientes: 0 })
const pagina = ref(1)
const totalPaginas = ref(1)
const totalRegistros = ref(0)

const cargandoCatalogos = ref(true)
const errorCatalogos = ref(false)
const cargandoListado = ref(false)
const errorListado = ref('')

const incluirEntregadas = ref(false)
const modoBusqueda = ref<ModoBusqueda>('dni')
const busquedaActiva = ref<BusquedaActiva>(null)

const dniBusqueda = ref('')
const errorDni = ref('')
const nombreBusqueda = ref('')
const errorNombre = ref('')
const sectorBusqueda = ref('')

const personasSeleccionadas = computed(() => retiroStore.seleccionadas)
const seleccionadasLista = computed(() => retiroStore.seleccionadasLista)
const seleccionExpandida = ref(false)
const seleccionandoTodas = ref(false)
const confirmacionExito = ref('')

let consultaListadoId = 0
let temporizadorReloj: ReturnType<typeof setInterval> | undefined
let temporizadorExito: ReturnType<typeof setTimeout> | undefined

const comidaIdPorTurno = computed(() => {
  const mapa = new Map<TurnoClave, number>()
  for (const tipo of tiposComida.value) {
    const clave = normalizarClaveComida(tipo.nombre)
    if (clave) mapa.set(clave, tipo.id)
  }
  return mapa
})

const nombresComidaPorId = computed(() => {
  const mapa = new Map<number, string>()
  for (const tipo of tiposComida.value) {
    mapa.set(tipo.id, tipo.nombre)
  }
  return mapa
})

const visiblesSeleccionables = computed(() =>
  esTurnoOperable.value ? solicitudesPagina.value.filter((sol) => !sol.entregada) : [],
)

const todasVisiblesSeleccionadas = computed(
  () =>
    visiblesSeleccionables.value.length > 0 &&
    visiblesSeleccionables.value.every((sol) => personasSeleccionadas.value.has(sol.persona.id)),
)

const todasPendientesSeleccionadas = computed(() => {
  if (totalesTab.value.pendientes === 0) return false
  if (
    totalPaginas.value <= 1 &&
    (!busquedaActiva.value || busquedaActiva.value.tipo === 'sector') &&
    !incluirEntregadas.value
  ) {
    return todasVisiblesSeleccionadas.value
  }
  return (
    personasSeleccionadas.value.size >= totalesTab.value.pendientes &&
    visiblesSeleccionables.value.every((sol) => personasSeleccionadas.value.has(sol.persona.id))
  )
})

const tituloListado = computed(() => {
  const nombreComida = ETIQUETA_TURNO[turnoSeleccionado.value]
  if (!busquedaActiva.value) {
    return `${nombreComida} · ${esTurnoOperable.value && !incluirEntregadas.value ? 'Pendientes' : 'Solicitudes'}`
  }
  if (busquedaActiva.value.tipo === 'dni') {
    return `${nombreComida} · DNI ${busquedaActiva.value.valor}`
  }
  if (busquedaActiva.value.tipo === 'nombre') {
    return `${nombreComida} · «${busquedaActiva.value.valor}»`
  }
  return `${nombreComida} · ${esTurnoOperable.value && !incluirEntregadas.value ? 'Pendientes de' : 'Solicitudes de'} ${busquedaActiva.value.sectorNombre}`
})

const ayudaDni = computed(() => {
  if (errorDni.value) return ''
  return 'Entre 7 y 9 dígitos.'
})

function sincronizarTurnoConReloj(): void {
  const anteriorFechaServicio = fechaServicio.value
  const anteriorCalculado = turnoCalculado.value
  const ahora = new Date()
  ahoraRef.value = ahora
  const nuevoCalculado = calcularTurnoPorHora(horariosTurno.value)
  const nuevaFechaServicio = fechaServicioISO(horariosTurno.value, ahora)

  if (nuevaFechaServicio === anteriorFechaServicio && nuevoCalculado === anteriorCalculado) {
    return
  }

  turnoCalculado.value = nuevoCalculado
  retiroStore.setContextoTurno(nuevaFechaServicio, nuevoCalculado, nombresComidaPorId.value)
  if (turnoSeleccionado.value === anteriorCalculado || nuevaFechaServicio !== anteriorFechaServicio) {
    turnoSeleccionado.value = nuevoCalculado
    busquedaActiva.value = null
    void cargarListado(1)
  }
}

async function traerSectoresActivos(): Promise<Opcion[]> {
  const primera = await listarSectores({ estado: 'activo', page: 1 })
  const lista: Opcion[] = [...(primera.data.sectores ?? [])]
  const totalPags = primera.data.total_paginas ?? 1
  for (let p = 2; p <= totalPags; p++) {
    const respuesta = await listarSectores({ estado: 'activo', page: p })
    lista.push(...(respuesta.data.sectores ?? []))
  }
  return lista
}

async function cargarCatalogos(): Promise<void> {
  cargandoCatalogos.value = true
  errorCatalogos.value = false
  try {
    const [listaSectores, listaComidas] = await Promise.all([
      traerSectoresActivos(),
      listarTiposComida().then((resp) => resp.data as Opcion[]),
    ])
    sectores.value = listaSectores
    tiposComida.value = listaComidas
  } catch {
    errorCatalogos.value = true
  } finally {
    cargandoCatalogos.value = false
  }
}

async function cargarListado(nuevaPagina = 1): Promise<void> {
  const tipoComidaId = comidaIdPorTurno.value.get(turnoSeleccionado.value)
  if (!tipoComidaId) return

  const actual = ++consultaListadoId
  cargandoListado.value = true
  errorListado.value = ''

  const params: Record<string, string | number | undefined> = {
    fecha: fechaServicio.value,
    tipo_comida_id: tipoComidaId,
    page: nuevaPagina,
  }

  if (busquedaActiva.value?.tipo === 'dni') {
    params.dni = busquedaActiva.value.valor
  } else if (busquedaActiva.value?.tipo === 'nombre') {
    params.nombre = busquedaActiva.value.valor
  } else if (busquedaActiva.value?.tipo === 'sector') {
    params.sector_id = busquedaActiva.value.sectorId
    if (esTurnoOperable.value && !incluirEntregadas.value) {
      params.solo_pendientes = 'true'
    }
  } else if (esTurnoOperable.value && !incluirEntregadas.value) {
    params.solo_pendientes = 'true'
  }

  try {
    const respuesta = await buscarComidasAutorizadas(params)
    if (actual !== consultaListadoId) return
    const datos = respuesta.data
    const pag = datos.paginacion
    if (nuevaPagina > (pag?.total_paginas ?? 1) && (pag?.total_paginas ?? 1) >= 1) {
      await cargarListado(pag.total_paginas)
      return
    }
    solicitudesPagina.value = datos.comidas ?? []
    totalesTab.value = datos.totales ?? { autorizadas: 0, entregadas: 0, pendientes: 0 }
    pagina.value = pag?.pagina ?? 1
    totalPaginas.value = pag?.total_paginas ?? 1
    totalRegistros.value = pag?.total ?? solicitudesPagina.value.length
  } catch (errorApi) {
    if (actual === consultaListadoId) {
      const api = errorApi as ApiError
      errorListado.value =
        api?.mensaje || 'No se pudieron cargar las solicitudes de esta comida.'
    }
  } finally {
    if (actual === consultaListadoId) cargandoListado.value = false
  }
}

async function reintentarTodo(): Promise<void> {
  if (!tiposComida.value.length) {
    await cargarCatalogos()
  }
  if (!errorCatalogos.value) {
    await cargarListado(pagina.value)
  }
}

function seleccionarTurno(turno: TurnoClave): void {
  if (turnoSeleccionado.value === turno) return
  turnoSeleccionado.value = turno
  void cargarListado(1)
}

function alternarIncluirEntregadas(): void {
  incluirEntregadas.value = !incluirEntregadas.value
  void cargarListado(1)
}

function escribirDni(evento: Event): void {
  const campo = evento.target as HTMLInputElement
  const limpio = sanearDni(campo.value)
  if (campo.value !== limpio) campo.value = limpio
  dniBusqueda.value = limpio
}

function escribirNombre(evento: Event): void {
  const campo = evento.target as HTMLInputElement
  const limpio = sanearNombre(campo.value)
  if (campo.value !== limpio) campo.value = limpio
  nombreBusqueda.value = limpio
}

function ejecutarBusquedaDni(): void {
  const error = validarDniKiosco(dniBusqueda.value, true)
  errorDni.value = error
  if (error) return

  busquedaActiva.value = { tipo: 'dni', valor: dniBusqueda.value.trim() }
  void cargarListado(1)
}

function ejecutarBusquedaNombre(): void {
  const termino = nombreBusqueda.value.trim()
  if (!termino) {
    errorNombre.value = 'Ingresá un nombre o apellido para buscar.'
    return
  }
  if (termino.length > 101) {
    errorNombre.value = 'El texto de búsqueda no puede superar los 101 caracteres.'
    return
  }
  errorNombre.value = ''
  busquedaActiva.value = { tipo: 'nombre', valor: termino }
  void cargarListado(1)
}

function ejecutarBusquedaSector(valorSector: string): void {
  if (!valorSector) {
    volverAlInicioDeBusqueda()
    return
  }
  const sectorId = Number(valorSector)
  const sector = sectores.value.find((item) => item.id === sectorId)
  if (!sector) return
  busquedaActiva.value = { tipo: 'sector', sectorId, sectorNombre: sector.nombre }
  void cargarListado(1)
}

function volverAlInicioDeBusqueda(): void {
  busquedaActiva.value = null
  errorDni.value = ''
  errorNombre.value = ''
  dniBusqueda.value = ''
  nombreBusqueda.value = ''
  sectorBusqueda.value = ''
  void cargarListado(1)
}

function limpiarDni(): void {
  dniBusqueda.value = ''
  errorDni.value = ''
  if (busquedaActiva.value?.tipo === 'dni') {
    busquedaActiva.value = null
    void cargarListado(1)
  }
}

function limpiarNombre(): void {
  nombreBusqueda.value = ''
  errorNombre.value = ''
  if (busquedaActiva.value?.tipo === 'nombre') {
    busquedaActiva.value = null
    void cargarListado(1)
  }
}

function alternarSeleccion(solicitud: SolicitudAutorizada): void {
  if (!esTurnoOperable.value || solicitud.entregada) return
  retiroStore.alternarPersona(solicitud)
}

function quitarDeSeleccion(personaId: number): void {
  retiroStore.quitarPersona(personaId)
}

function limpiarSeleccion(): void {
  retiroStore.limpiarSeleccion()
}

function alternarSeleccionVisibles(): void {
  if (!esTurnoOperable.value) return
  const copia = new Map(personasSeleccionadas.value)
  if (todasVisiblesSeleccionadas.value) {
    for (const sol of visiblesSeleccionables.value) {
      copia.delete(sol.persona.id)
    }
  } else {
    for (const sol of visiblesSeleccionables.value) {
      copia.set(sol.persona.id, sol)
    }
  }
  retiroStore.reemplazarMapa(copia)
}

async function seleccionarTodasLasPendientes(): Promise<void> {
  if (!esTurnoOperable.value || seleccionandoTodas.value || totalesTab.value.pendientes === 0) {
    return
  }
  const tipoComidaId = comidaIdPorTurno.value.get(turnoSeleccionado.value)
  if (!tipoComidaId) return

  const baseParams: Record<string, string | number | undefined> = {
    fecha: fechaServicio.value,
    tipo_comida_id: tipoComidaId,
    solo_pendientes: 'true',
  }
  if (busquedaActiva.value?.tipo === 'dni') {
    baseParams.dni = busquedaActiva.value.valor
  } else if (busquedaActiva.value?.tipo === 'nombre') {
    baseParams.nombre = busquedaActiva.value.valor
  } else if (busquedaActiva.value?.tipo === 'sector') {
    baseParams.sector_id = busquedaActiva.value.sectorId
  }

  const vistaActualSoloPendientes =
    (!busquedaActiva.value || busquedaActiva.value.tipo === 'sector') &&
    !incluirEntregadas.value

  seleccionandoTodas.value = true
  errorListado.value = ''
  try {
    const copia = new Map(personasSeleccionadas.value)
    const agregarSolicitudes = (lista: SolicitudAutorizada[]) => {
      for (const sol of lista) {
        if (!sol.entregada) {
          copia.set(sol.persona.id, sol)
        }
      }
    }

    const paginasPendientes: number[] = []
    if (vistaActualSoloPendientes) {
      agregarSolicitudes(solicitudesPagina.value)
      for (let p = 1; p <= totalPaginas.value; p++) {
        if (p !== pagina.value) paginasPendientes.push(p)
      }
    } else {
      const primera = await buscarComidasAutorizadas({ ...baseParams, page: 1 })
      agregarSolicitudes(primera.data.comidas ?? [])
      const totalPags = primera.data.paginacion?.total_paginas ?? 1
      for (let p = 2; p <= totalPags; p++) {
        paginasPendientes.push(p)
      }
    }

    for (let i = 0; i < paginasPendientes.length; i += 5) {
      const lote = paginasPendientes.slice(i, i + 5)
      const respuestas = await Promise.all(
        lote.map((p) => buscarComidasAutorizadas({ ...baseParams, page: p })),
      )
      for (const resp of respuestas) {
        agregarSolicitudes(resp.data.comidas ?? [])
      }
    }

    retiroStore.reemplazarMapa(copia)
  } catch (errorApi) {
    const api = errorApi as ApiError
    errorListado.value =
      api?.mensaje || 'No se pudieron seleccionar todas las solicitudes pendientes.'
  } finally {
    seleccionandoTodas.value = false
  }
}

function irAConfirmarRetiro(): void {
  if (!esTurnoOperable.value || !seleccionadasLista.value.length) return
  retiroStore.setContextoTurno(
    fechaServicio.value,
    turnoCalculado.value,
    nombresComidaPorId.value,
  )
  void router.push({ name: 'kiosco-retiro' })
}

function mostrarConfirmacionTemporal(texto: string): void {
  clearTimeout(temporizadorExito)
  confirmacionExito.value = texto
  temporizadorExito = setTimeout(() => {
    confirmacionExito.value = ''
  }, 5000)
}

watch(dniBusqueda, (nuevoValor) => {
  errorDni.value = validarDniKiosco(nuevoValor, false)
})

watch(nombreBusqueda, (nuevoValor) => {
  if (nuevoValor.trim()) errorNombre.value = ''
})

watch(
  () => seleccionadasLista.value.length,
  (cantidad) => {
    if (cantidad === 0) seleccionExpandida.value = false
  },
)

watch(
  () => configStore.configuracion?.horarios_comida,
  () => {
    sincronizarTurnoConReloj()
  },
)

onMounted(async () => {
  const mensajeConfirmado = retiroStore.consumirConfirmacion()
  if (mensajeConfirmado) {
    mostrarConfirmacionTemporal(mensajeConfirmado)
  }
  if (!configStore.configuracion) {
    await configStore.cargar()
  }
  sincronizarTurnoConReloj()
  await cargarCatalogos()
  retiroStore.setContextoTurno(
    fechaServicio.value,
    turnoCalculado.value,
    nombresComidaPorId.value,
  )
  if (!errorCatalogos.value) {
    await cargarListado(1)
  }
  temporizadorReloj = setInterval(sincronizarTurnoConReloj, 30_000)
})

onBeforeUnmount(() => {
  clearInterval(temporizadorReloj)
  clearTimeout(temporizadorExito)
})
</script>

<template>
  <section
    class="mx-auto grid w-full max-w-[1760px] gap-4 pt-2 max-[767px]:pt-14"
    :class="esTurnoOperable && seleccionadasLista.length ? 'pb-28' : 'pb-6'"
    aria-labelledby="titulo-kiosco"
  >
    <header class="grid gap-5">
      <div class="kiosco__cabecera flex flex-wrap items-end justify-between gap-3 min-[768px]:pr-[clamp(300px,30vw,520px)]">
        <div class="flex flex-wrap items-baseline gap-x-3 gap-y-0.5">
          <h1
            id="titulo-kiosco"
            class="text-[clamp(1.375rem,2.2vw,1.875rem)] leading-tight font-extrabold text-[var(--color-bosque)]"
          >
            Entrega de comidas
          </h1>
          <p class="m-0 text-[length:var(--text-body-sm)] font-medium text-[var(--color-musgo-gris)]">
            Turno del día {{ fechaVisible }}
          </p>
        </div>        
      </div>

      <nav
        class="grid grid-cols-4 gap-2.5 max-[900px]:grid-cols-2"
        role="tablist"
        aria-label="Selector de momento de comida"
      >
        <Button
          v-for="turno in ORDEN_TURNOS"
          :key="turno"
          type="button"
          role="tab"
          :variant="turnoSeleccionado === turno ? 'blue' : 'outline'"
          size="touch"
          class="h-auto min-h-14 min-w-12 touch-manipulation flex-col items-start gap-0.5 rounded-[var(--radius-cards)] border-[1.5px] px-4 py-2.5 text-left whitespace-normal shadow-xs"
          :class="
            turnoSeleccionado === turno
              ? 'border-[var(--color-ludovica)] bg-[var(--color-ludovica)] text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:border-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]'
              : 'border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]'
          "
          :aria-selected="turnoSeleccionado === turno"
          @click="seleccionarTurno(turno)"
        >
          <span class="flex w-full items-center justify-between gap-2">
            <strong class="text-[length:var(--text-body)] font-bold">{{ ETIQUETA_TURNO[turno] }}</strong>
            <span
              v-if="turno === turnoCalculado"
              class="rounded-[var(--radius-pills)] px-2 py-0.5 text-[length:var(--text-caption)] font-bold"
              :class="
                turnoSeleccionado === turno
                  ? 'bg-[var(--color-ambar)] text-[#0a2e2c]'
                  : 'border border-[var(--color-salvia)]/70 bg-[var(--color-niebla-menta)] text-[var(--color-bosque)]'
              "
            >
              En curso
            </span>
          </span>
          <small
            class="text-[length:var(--text-caption)] tabular-nums"
            :class="
              turnoSeleccionado === turno
                ? 'text-[var(--color-hueso)]/90 dark:text-[var(--color-pino)]/90'
                : 'text-[var(--color-musgo-gris)]'
            "
          >
            {{ horariosTurno[turno].inicio }} – {{ horariosTurno[turno].fin }}
          </small>
        </Button>
      </nav>
    </header>

    <section
      v-if="confirmacionExito"
      class="flex flex-wrap items-center justify-between gap-3 rounded-[var(--radius-cards)] border border-[var(--color-success)] bg-[var(--color-rocio)] px-[18px] py-3.5 text-[var(--color-tinta)]"
      role="status"
      aria-live="polite"
    >
      <div class="flex items-center gap-2.5">
        <CircleCheckIcon class="size-6 shrink-0 text-[var(--color-success)]" aria-hidden="true" />
        <p class="m-0 font-bold">{{ confirmacionExito }}</p>
      </div>
      <Button
        type="button"
        variant="outline"
        size="touch"
        class="min-w-12 touch-manipulation border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
        @click="confirmacionExito = ''"
      >
        Aceptar
      </Button>
    </section>

    <div class="grid grid-cols-[minmax(320px,420px)_minmax(0,1fr)] items-start gap-4 max-[767px]:grid-cols-1">
      <section
        class="grid min-w-0 gap-3 rounded-[var(--radius-cards)] border border-[var(--color-plata)] bg-[var(--color-hueso)] dark:border-[#2e4a47] p-4 text-[var(--color-tinta)] min-[768px]:sticky min-[768px]:top-3 min-[768px]:max-h-[calc(100dvh-1.5rem)] min-[768px]:overflow-y-auto"
        aria-labelledby="titulo-busqueda"
      >
        <h2 id="titulo-busqueda" class="m-0 text-[length:var(--text-subheading)] text-[var(--color-bosque)]">Buscar personas</h2>

        <div class="grid grid-cols-[auto_1fr_auto] gap-2 max-[767px]:grid-cols-1" role="tablist" aria-label="Criterio de búsqueda">
          <Button
            id="tab-dni"
            type="button"
            role="tab"
            :variant="modoBusqueda === 'dni' ? 'blue' : 'outline'"
            size="touch"
            class="h-auto min-h-12 min-w-12 touch-manipulation rounded-[var(--radius-pills)] border-[1.5px] px-3.5 py-2 text-center text-[length:var(--text-body-sm)] leading-tight font-semibold whitespace-normal"
            :class="
              modoBusqueda === 'dni'
                ? 'border-[var(--color-ludovica)] bg-[var(--color-ludovica)] text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:border-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]'
                : 'border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]'
            "
            :aria-selected="modoBusqueda === 'dni'"
            aria-controls="panel-busqueda-dni"
            @click="modoBusqueda = 'dni'"
          >
            DNI
          </Button>
          <Button
            id="tab-nombre"
            type="button"
            role="tab"
            :variant="modoBusqueda === 'nombre' ? 'blue' : 'outline'"
            size="touch"
            class="h-auto min-h-12 min-w-12 touch-manipulation rounded-[var(--radius-pills)] border-[1.5px] px-3.5 py-2 text-center text-[length:var(--text-body-sm)] leading-tight font-semibold whitespace-normal"
            :class="
              modoBusqueda === 'nombre'
                ? 'border-[var(--color-ludovica)] bg-[var(--color-ludovica)] text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:border-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]'
                : 'border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]'
            "
            :aria-selected="modoBusqueda === 'nombre'"
            aria-controls="panel-busqueda-nombre"
            @click="modoBusqueda = 'nombre'"
          >
            Nombre o apellido
          </Button>
          <Button
            id="tab-sector"
            type="button"
            role="tab"
            :variant="modoBusqueda === 'sector' ? 'blue' : 'outline'"
            size="touch"
            class="h-auto min-h-12 min-w-12 touch-manipulation rounded-[var(--radius-pills)] border-[1.5px] px-3.5 py-2 text-center text-[length:var(--text-body-sm)] leading-tight font-semibold whitespace-normal"
            :class="
              modoBusqueda === 'sector'
                ? 'border-[var(--color-ludovica)] bg-[var(--color-ludovica)] text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:border-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]'
                : 'border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]'
            "
            :aria-selected="modoBusqueda === 'sector'"
            aria-controls="panel-busqueda-sector"
            @click="modoBusqueda = 'sector'"
          >
            Sector
          </Button>
        </div>

        <div
          v-show="modoBusqueda === 'dni'"
          id="panel-busqueda-dni"
          role="tabpanel"
          aria-labelledby="tab-dni"
          class="grid gap-2.5"
        >
          <div class="grid gap-1.5">
            <Label for="busqueda-dni">Número de DNI</Label>
            <Input
              id="busqueda-dni"
              v-model="dniBusqueda"
              type="text"
              inputmode="none"
              autocomplete="off"
              maxlength="12"
              placeholder="Ej: 30000001"
              class="min-h-13 rounded-[var(--radius-inputs)] border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] px-3 py-1.5 text-[1.625rem] md:text-[1.625rem] font-semibold tracking-[0.04em] text-[var(--color-tinta)] tabular-nums dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)]"
              :aria-invalid="!!errorDni"
              :aria-describedby="errorDni ? 'error-dni' : 'ayuda-dni'"
              @input="escribirDni"
              @paste.prevent
              @copy.prevent
              @cut.prevent
              @drop.prevent
              @keydown.enter.prevent="ejecutarBusquedaDni"
            />
            <p
              v-if="errorDni"
              id="error-dni"
              class="m-0 text-[length:var(--text-caption)] font-semibold text-[var(--color-error)]"
              role="alert"
            >
              {{ errorDni }}
            </p>
            <p v-else id="ayuda-dni" class="m-0 text-[length:var(--text-caption)] text-[var(--color-musgo-gris)]">
              {{ ayudaDni }}
            </p>
          </div>

          <TecladoNumericoDni
            v-model="dniBusqueda"
            :deshabilitado="cargandoListado"
            @buscar="ejecutarBusquedaDni"
            @limpiar="limpiarDni"
          />
        </div>

        <form
          v-show="modoBusqueda === 'nombre'"
          id="panel-busqueda-nombre"
          role="tabpanel"
          aria-labelledby="tab-nombre"
          class="grid gap-3.5"
          novalidate
          @submit.prevent="ejecutarBusquedaNombre"
        >
          <div class="grid gap-2">
            <Label for="busqueda-nombre">Nombre o apellido</Label>
            <Input
              id="busqueda-nombre"
              v-model="nombreBusqueda"
              type="text"
              autocomplete="off"
              maxlength="101"
              placeholder="Ej: López o Mariana"
              class="min-h-[52px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[length:var(--text-subheading)] md:text-[length:var(--text-subheading)] text-[var(--color-tinta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)]"
              :aria-invalid="!!errorNombre"
              :aria-describedby="errorNombre ? 'error-nombre' : undefined"
              @input="escribirNombre"
            />
            <p
              v-if="errorNombre"
              id="error-nombre"
              class="m-0 text-[length:var(--text-body-sm)] font-semibold text-[var(--color-error)]"
              role="alert"
            >
              {{ errorNombre }}
            </p>
          </div>
          <div class="flex flex-wrap gap-2.5">
            <Button
              type="submit"
              variant="blue"
              size="touch"
              class="min-w-12 touch-manipulation rounded-[var(--radius-buttons)] bg-[var(--color-ludovica)] font-bold text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]"
              :disabled="cargandoListado"
            >
              <SearchIcon aria-hidden="true" />
              <span>Buscar</span>
            </Button>
            <Button
              type="button"
              variant="outline"
              size="touch"
              class="min-w-12 touch-manipulation border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
              :disabled="cargandoListado"
              @click="limpiarNombre"
            >
              <RotateCcwIcon aria-hidden="true" />
              <span>Limpiar</span>
            </Button>
          </div>
        </form>

        <div
          v-show="modoBusqueda === 'sector'"
          id="panel-busqueda-sector"
          role="tabpanel"
          aria-labelledby="tab-sector"
          class="grid gap-3.5"
        >
          <div class="grid gap-2">
            <Label for="busqueda-sector">Sector del hospital</Label>
            <Select
              v-model="sectorBusqueda"
              :disabled="cargandoCatalogos || cargandoListado || !sectores.length"
              @update:model-value="(valor) => ejecutarBusquedaSector(String(valor ?? ''))"
            >
              <SelectTrigger
                id="busqueda-sector"
                class="min-h-[52px] w-full border-[var(--color-piedra)] bg-[var(--color-input)] text-[length:var(--text-body)] text-[var(--color-tinta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)]"
              >
                <SelectValue placeholder="Elegí un sector" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem
                  v-for="sector in sectores"
                  :key="sector.id"
                  :value="String(sector.id)"
                  class="min-h-12 text-base"
                >
                  {{ sector.nombre }}
                </SelectItem>
              </SelectContent>
            </Select>
          </div>
          <Button
            v-if="sectorBusqueda || busquedaActiva?.tipo === 'sector'"
            type="button"
            variant="outline"
            size="touch"
            class="min-w-12 touch-manipulation border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
            :disabled="cargandoListado"
            @click="volverAlInicioDeBusqueda"
          >
            <RotateCcwIcon aria-hidden="true" />
            <span>Ver todo {{ ETIQUETA_TURNO[turnoSeleccionado].toLowerCase() }}</span>
          </Button>
        </div>
      </section>

      <div class="grid min-w-0 gap-3.5">
        <section
          class="grid min-w-0 gap-3.5 rounded-[var(--radius-cards)] border border-[var(--color-plata)] bg-[var(--color-hueso)] dark:border-[#2e4a47] p-4 text-[var(--color-tinta)]"
          aria-labelledby="titulo-resultados"
        >
          <header class="grid gap-3">
            <div class="flex flex-wrap items-start justify-between gap-3">
              <div class="min-w-0 flex-1">
                <h2 id="titulo-resultados" class="m-0 text-[length:var(--text-subheading)] text-[var(--color-bosque)]">{{ tituloListado }}</h2>
                <p class="mt-0.5 mb-0 text-[length:var(--text-body-sm)] text-[var(--color-musgo-gris)] tabular-nums">
                  Página {{ pagina }} de {{ totalPaginas }} · {{ totalRegistros }}
                  solicitud{{ totalRegistros === 1 ? '' : 'es' }}
                  <template v-if="totalesTab.autorizadas > 0">
                    ({{ totalesTab.pendientes }} pendiente{{ totalesTab.pendientes === 1 ? '' : 's' }},
                    {{ totalesTab.entregadas }} entregada{{ totalesTab.entregadas === 1 ? '' : 's' }})
                  </template>
                </p>
              </div>

              <div class="flex shrink-0 flex-wrap items-center gap-2">
                <Button
                  v-if="busquedaActiva !== null"
                  type="button"
                  variant="outline"
                  size="touch"
                  class="min-w-12 touch-manipulation border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
                  @click="volverAlInicioDeBusqueda"
                >
                  Limpiar búsqueda
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  size="touch"
                  class="min-w-12 shrink-0 touch-manipulation border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
                  :disabled="cargandoCatalogos || cargandoListado"
                  aria-label="Actualizar listado"
                  @click="reintentarTodo"
                >
                  <RefreshCwIcon aria-hidden="true" />
                  <span>Actualizar</span>
                </Button>
              </div>
            </div>

            <div
              v-if="
                !esTurnoOperable ||
                busquedaActiva === null ||
                busquedaActiva.tipo === 'sector' ||
                visiblesSeleccionables.length > 1 ||
                totalesTab.pendientes > 0
              "
              class="flex flex-wrap items-center justify-between gap-2 border-t border-[var(--color-plata)]/70 pt-2.5 dark:border-[#2e4a47]"
            >
              <div class="flex flex-wrap items-center gap-2">
                <span
                  v-if="!esTurnoOperable"
                  role="note"
                  class="inline-flex min-h-10 items-center gap-1.5 rounded-[var(--radius-pills)] border border-[var(--color-salvia)]/60 bg-[var(--color-rocio)] px-3 py-1 text-[length:var(--text-body-sm)] font-semibold text-[var(--color-tinta)] dark:border-[#4b7d77] dark:bg-[#1c3330]"
                >
                  <LockIcon class="size-4 shrink-0 text-[var(--color-bosque)]" aria-hidden="true" />
                  <span>Solo lectura · Entregas solo en {{ ETIQUETA_TURNO[turnoCalculado] }}</span>
                </span>
                <Button
                  v-else-if="busquedaActiva === null || busquedaActiva.tipo === 'sector'"
                  type="button"
                  variant="outline"
                  size="touch"
                  class="min-w-12 touch-manipulation rounded-[var(--radius-pills)] border text-[length:var(--text-body-sm)] font-medium shadow-none"
                  :class="
                    incluirEntregadas
                      ? 'border-[var(--color-salvia)] bg-[var(--color-niebla-menta)] text-[var(--color-bosque)] hover:bg-[var(--color-menta-palida)] dark:border-[#588f88] dark:bg-[#173b39] dark:text-[var(--color-menta)] dark:hover:bg-[#1f4b48]'
                      : 'border-dashed border-[var(--color-piedra)]/80 bg-[var(--color-brote)]/80 text-[var(--color-musgo-gris)] hover:border-[var(--color-salvia)] hover:bg-[var(--color-niebla-menta)]/60 hover:text-[var(--color-tinta)] dark:border-[#4b7d77] dark:bg-[#192c2a] dark:text-[var(--color-musgo-gris)] dark:hover:border-[#588f88] dark:hover:bg-[#213835] dark:hover:text-[var(--color-tinta)]'
                  "
                  :aria-pressed="incluirEntregadas"
                  @click="alternarIncluirEntregadas"
                >
                  <ListFilterIcon class="size-4 shrink-0" aria-hidden="true" />
                  <span>{{ incluirEntregadas ? 'Ver solo pendientes' : 'Ver entregadas' }}</span>
                </Button>
              </div>

              <div class="ml-auto flex flex-wrap items-center gap-2">
                <Button
                  v-if="!esTurnoOperable"
                  type="button"
                  variant="blue"
                  size="touch"
                  class="min-w-12 touch-manipulation rounded-[var(--radius-buttons)] bg-[var(--color-ludovica)] font-bold text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]"
                  @click="seleccionarTurno(turnoCalculado)"
                >
                  Ir a {{ ETIQUETA_TURNO[turnoCalculado] }}
                </Button>
                <template v-else>
                  <Button
                    v-if="visiblesSeleccionables.length > 1"
                    type="button"
                    variant="outline"
                    size="touch"
                    class="min-w-12 touch-manipulation border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
                    :disabled="cargandoListado || seleccionandoTodas"
                    @click="alternarSeleccionVisibles"
                  >
                    <UsersIcon aria-hidden="true" />
                    <span>
                      {{
                        todasVisiblesSeleccionadas
                          ? 'Quitar página'
                          : `Seleccionar página (${visiblesSeleccionables.length})`
                      }}
                    </span>
                  </Button>
                  <Button
                    v-if="totalesTab.pendientes > 0"
                    type="button"
                    variant="outline"
                    size="touch"
                    class="min-w-12 touch-manipulation border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
                    :disabled="cargandoListado || seleccionandoTodas || todasPendientesSeleccionadas"
                    @click="seleccionarTodasLasPendientes"
                  >
                    <CheckIcon aria-hidden="true" />
                    <span>
                      {{
                        seleccionandoTodas
                          ? 'Seleccionando todas…'
                          : `Seleccionar todas (${totalesTab.pendientes})`
                      }}
                    </span>
                  </Button>
                </template>
              </div>
            </div>
          </header>

          <CargandoIndicador
            v-if="cargandoCatalogos || cargandoListado"
            :texto="`Cargando solicitudes de ${ETIQUETA_TURNO[turnoSeleccionado]}…`"
          />

          <div
            v-else-if="errorCatalogos || errorListado"
            class="grid justify-items-center gap-3 rounded-[var(--radius-cards)] border border-[var(--color-error)] p-5 text-center"
            role="alert"
          >
            <p class="m-0 font-semibold text-[var(--color-error)]">
              {{ errorListado || 'No se pudieron cargar los datos iniciales del kiosco.' }}
            </p>
            <Button
              type="button"
              variant="outline"
              size="touch"
              class="min-w-12 touch-manipulation border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
              @click="reintentarTodo"
            >
              Reintentar
            </Button>
          </div>

          <EstadoVacio
            v-else-if="!solicitudesPagina.length"
            :titulo="
              busquedaActiva
                ? 'No se encontraron coincidencias'
                : `No hay solicitudes para mostrar en ${ETIQUETA_TURNO[turnoSeleccionado]}`
            "
            :descripcion="
              busquedaActiva
                ? 'Verificá los datos ingresados o limpiá la búsqueda.'
                : 'Cuando haya autorizaciones para esta comida aparecerán aquí.'
            "
          >
            <Button
              v-if="busquedaActiva"
              type="button"
              variant="outline"
              size="touch"
              class="min-w-12 touch-manipulation border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
              @click="volverAlInicioDeBusqueda"
            >
              Limpiar búsqueda
            </Button>
          </EstadoVacio>

          <template v-else>
            <ul class="m-0 grid list-none gap-2.5 p-0 min-[1360px]:grid-cols-2">
              <li
                v-for="sol in solicitudesPagina"
                :key="sol.solicitud_id"
                class="flex flex-wrap items-center justify-between gap-2.5 rounded-[var(--radius-cards)] border px-3.5 py-2.5"
                :class="
                  esTurnoOperable && personasSeleccionadas.has(sol.persona.id)
                    ? 'border-[var(--color-ludovica)] bg-[var(--color-niebla-menta)]'
                    : 'border-[var(--color-plata)] bg-[var(--color-brote)]'
                "
              >
                <div class="min-w-0 flex-1">
                  <h3 class="m-0 text-[length:var(--text-subheading)] leading-tight font-bold text-[var(--color-bosque)]">
                    {{ sol.persona.apellido }}, {{ sol.persona.nombre }}
                  </h3>
                  <p class="mt-1 mb-0 flex flex-wrap items-center gap-1.5 text-[length:var(--text-body-sm)] font-medium text-[var(--color-musgo-gris)] tabular-nums">
                    <span>DNI {{ sol.persona.dni }}</span>
                    <span aria-hidden="true">·</span>
                    <span>{{ sol.sector.nombre }}</span>
                    <span aria-hidden="true">·</span>
                    <span
                      class="rounded-[var(--radius-pills)] border border-[var(--color-salvia)]/60 bg-[var(--color-niebla-menta)] px-2 py-0.5 text-[length:var(--text-caption)] font-bold text-[var(--color-bosque)]"
                    >
                      {{ sol.tipo_menu.nombre }}
                    </span>
                  </p>
                </div>

                <div class="flex flex-wrap items-center gap-2">
                  <span
                    v-if="sol.entregada"
                    class="inline-flex items-center gap-1.5 rounded-[var(--radius-pills)] border border-[color-mix(in_srgb,var(--color-success)_40%,transparent)] bg-[color-mix(in_srgb,var(--color-success)_14%,var(--color-hueso))] px-3 py-1.5 text-[length:var(--text-body-sm)] font-bold text-[var(--color-success)]"
                  >
                    <CircleCheckIcon class="size-[18px] shrink-0" aria-hidden="true" />
                    Entregada
                  </span>

                  <Button
                    v-else-if="esTurnoOperable"
                    type="button"
                    :variant="personasSeleccionadas.has(sol.persona.id) ? 'blue' : 'outline'"
                    size="touch"
                    class="min-w-12 touch-manipulation rounded-[var(--radius-buttons)] border-[1.5px] font-bold"
                    :class="
                      personasSeleccionadas.has(sol.persona.id)
                        ? 'border-[var(--color-ludovica)] bg-[var(--color-ludovica)] text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:border-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]'
                        : 'border-[color-mix(in_srgb,var(--color-ambar)_80%,#b47b00)] bg-[color-mix(in_srgb,var(--color-ambar)_22%,var(--color-hueso))] text-[#5c3d00] hover:bg-[color-mix(in_srgb,var(--color-ambar)_36%,var(--color-hueso))] dark:border-[var(--color-ambar)]/60 dark:bg-[color-mix(in_srgb,var(--color-ambar)_16%,var(--color-hueso))] dark:text-[var(--color-ambar)] dark:hover:bg-[color-mix(in_srgb,var(--color-ambar)_28%,var(--color-hueso))]'
                    "
                    :aria-pressed="personasSeleccionadas.has(sol.persona.id)"
                    @click="alternarSeleccion(sol)"
                  >
                    <CheckIcon v-if="personasSeleccionadas.has(sol.persona.id)" aria-hidden="true" />
                    <ClockIcon v-else aria-hidden="true" />
                    <span>
                      {{ personasSeleccionadas.has(sol.persona.id) ? 'Seleccionada' : 'Pendiente · Seleccionar' }}
                    </span>
                  </Button>

                  <span
                    v-else
                    class="inline-flex items-center gap-1.5 rounded-[var(--radius-pills)] bg-[var(--color-ambar)] px-3 py-1.5 text-[length:var(--text-body-sm)] font-bold text-[#0a2e2c]"
                  >
                    <ClockIcon class="size-[18px] shrink-0" aria-hidden="true" />
                    Pendiente
                  </span>
                </div>
              </li>
            </ul>

            <nav
              v-if="totalPaginas > 1"
              class="flex flex-wrap items-center justify-between gap-3 border-t border-[var(--color-plata)] pt-3"
              aria-label="Paginación de solicitudes"
            >
              <Button
                type="button"
                variant="outline"
                size="touch"
                class="min-w-12 touch-manipulation border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
                :disabled="pagina <= 1 || cargandoListado"
                @click="cargarListado(pagina - 1)"
              >
                <ChevronLeftIcon aria-hidden="true" />
                <span>Anterior</span>
              </Button>

              <span class="text-[length:var(--text-body-sm)] font-semibold text-[var(--color-musgo-gris)] tabular-nums">
                Página {{ pagina }} de {{ totalPaginas }}
              </span>

              <Button
                type="button"
                variant="outline"
                size="touch"
                class="min-w-12 touch-manipulation border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
                :disabled="pagina >= totalPaginas || cargandoListado"
                @click="cargarListado(pagina + 1)"
              >
                <span>Siguiente</span>
                <ChevronRightIcon aria-hidden="true" />
              </Button>
            </nav>
          </template>
        </section>

        <aside
          v-if="esTurnoOperable && seleccionadasLista.length"
          class="fixed inset-x-4 bottom-3 z-30 mx-auto grid max-w-[1760px] gap-2.5 rounded-[var(--radius-cards)] border-2 border-[var(--color-ludovica)] bg-[var(--color-hueso)] px-4 py-3 text-[var(--color-tinta)] shadow-[var(--shadow-menu)]"
          aria-label="Personas seleccionadas para retiro"
        >
          <div
            v-if="seleccionExpandida"
            id="lista-seleccionadas-kiosco"
            class="max-h-[36dvh] overflow-y-auto border-b border-[var(--color-plata)] pb-2.5"
          >
            <ul class="m-0 flex list-none flex-wrap gap-1.5 p-0">
              <li
                v-for="sol in seleccionadasLista"
                :key="sol.persona.id"
                class="inline-flex min-h-8 max-h-10 items-center gap-1 rounded-[var(--radius-pills)] border border-[var(--color-plata)] bg-[var(--color-brote)] py-0.5 pr-1 pl-3 text-[length:var(--text-body-sm)] font-semibold"
              >
                <span>{{ sol.persona.apellido }}, {{ sol.persona.nombre }}</span>
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  class="-mr-1 -my-0.5 size-12 rounded-full text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)]"
                  :aria-label="`Quitar a ${sol.persona.apellido}, ${sol.persona.nombre} del retiro`"
                  @click="quitarDeSeleccion(sol.persona.id)"
                >
                  <XIcon class="size-[18px]" aria-hidden="true" />
                </Button>
              </li>
            </ul>
          </div>

          <div class="flex flex-wrap items-center justify-between gap-2.5">
            <div class="flex flex-wrap items-center gap-2">
              <strong class="text-[length:var(--text-body-sm)]">
                {{ seleccionadasLista.length }} persona{{ seleccionadasLista.length === 1 ? '' : 's' }}
                para retirar {{ ETIQUETA_TURNO[turnoCalculado] }}
              </strong>
              <Button
                type="button"
                variant="outline"
                size="touch"
                class="min-w-12 touch-manipulation rounded-[var(--radius-pills)] border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] px-3 text-[length:var(--text-body-sm)] font-semibold text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
                :aria-expanded="seleccionExpandida"
                aria-controls="lista-seleccionadas-kiosco"
                @click="seleccionExpandida = !seleccionExpandida"
              >
                <ChevronDownIcon v-if="seleccionExpandida" class="size-4" aria-hidden="true" />
                <ChevronUpIcon v-else class="size-4" aria-hidden="true" />
                <span>{{ seleccionExpandida ? 'Ocultar lista' : 'Ver seleccionadas' }}</span>
              </Button>
            </div>

            <div class="flex flex-wrap gap-2 max-[767px]:w-full max-[767px]:[&>button]:flex-1">
              <Button
                type="button"
                variant="outline"
                size="touch"
                class="min-w-12 touch-manipulation border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
                @click="limpiarSeleccion"
              >
                Limpiar selección
              </Button>
              <Button
                type="button"
                variant="blue"
                size="touch"
                class="min-w-12 touch-manipulation rounded-[var(--radius-buttons)] bg-[var(--color-ludovica)] text-[length:var(--text-subheading)] font-bold text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]"
                @click="irAConfirmarRetiro"
              >
                Continuar al retiro
              </Button>
            </div>
          </div>
        </aside>
      </div>
    </div>
  </section>
</template>
