<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import Chip from '@/components/Chip.vue'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
import { Button } from '@/components/ui/button'
import type { ApiError } from '@/api/http'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { buscarPersonal, crearPedido, listarCupos, listarTiposComida, listarTiposPersonal } from '../services/pedidosService'
import { sanearBusqueda } from '@/modules/entrega/kiosco'
import { useConfigStore } from '@/stores/config'
import { useToast } from '@/composables/useToast'

interface Opcion { id: number; nombre: string }
interface Persona {
  id: number
  dni: number
  nombre: string
  apellido: string
  tipo_personal: Opcion
  tipo_menu: Opcion
}
interface CupoInfo {
  id: number
  tipo_comida: Opcion
  cantidad: number
}
interface ConflictoPersona {
  person_id: number
  fecha?: string
  comida?: string
}

const emit = defineEmits<{
  (e: 'cancelar'): void
  (e: 'creado'): void
}>()

const configStore = useConfigStore()
const toast = useToast()

// Catálogos y datos
const personas = ref<Persona[]>([])
const comidas = ref<Opcion[]>([])
const tipoPersonalFijoId = ref<number | null>(null)
const tipoResidenteId = ref<number | null>(null)
const filtroTipoPersonal = ref('todos')
const ordenComidas = ['desayuno', 'almuerzo', 'merienda', 'cena']
const cupos = ref<Record<number, number>>({})
const cargando = ref(true)
const guardando = ref(false)
const errorGeneral = ref('')
const fechasEnConflicto = ref<string[]>([])
const personasExcluidas = ref<Array<{ id: number; nombre: string }>>([])
const paso = ref<'edicion' | 'revision' | 'resultado'>('edicion')
const payloadPendiente = ref<any | null>(null)
const resultadoCreacion = ref<any | null>(null)

// Formulario de periodicidad
const periodicidad = ref<'diaria' | 'semanal' | 'mensual'>('diaria')
const fechaUnica = ref('')
const fechaInicio = ref('')
const fechaFin = ref('')
const mesesCantidad = ref(1)
const diaExcluir = ref('')
const excluidos = ref<string[]>([])

// Selección de comensales y viandas: Map<person_id, Set<comida_nombre_lower>>
const seleccion = ref<Record<number, Record<string, boolean>>>({})
const busquedaPersonal = ref('')
const pagina = ref(1)
const personasDelTipo = computed(() => filtroTipoPersonal.value === 'todos'
  ? personas.value
  : personas.value.filter((p) => String(p.tipo_personal.id) === filtroTipoPersonal.value))
const comidaAsignadaATodos = (nombre: string) => personasDelTipo.value.length > 0 && personasDelTipo.value.every((p) => seleccion.value[p.id]?.[nombre.toLowerCase()])

const personasFiltradas = computed(() => {
  const termino = busquedaPersonal.value.trim().normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase()
  if (!termino) return personasDelTipo.value
  return personasDelTipo.value.filter((persona) =>
    `${persona.nombre} ${persona.apellido} ${persona.apellido} ${persona.nombre} ${persona.dni}`
      .normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase().includes(termino),
  )
})

// Se paginan solo las filas visibles: la selección sirve para totales y para el envío.
const porPagina = computed(() => configStore.configuracion?.elementos_por_pagina ?? 10)
const totalPaginas = computed(() => Math.max(1, Math.ceil(personasFiltradas.value.length / porPagina.value)))
const personasPagina = computed(() => {
  const inicio = (pagina.value - 1) * porPagina.value
  return personasFiltradas.value.slice(inicio, inicio + porPagina.value)
})
watch([busquedaPersonal, filtroTipoPersonal], () => { pagina.value = 1 })

const horaCorte = computed(() => configStore.configuracion?.hora_corte_pedidos ?? '18:00:00')

const fechaMinima = computed(() => {
  const hoy = new Date()
  hoy.setDate(hoy.getDate() + 1)
  return hoy.toISOString().slice(0, 10)
})

const fechaMinimaRango = computed(() => new Date().toISOString().slice(0, 10))

function fechaVisible(fecha: string) {
  const [anio, mes, dia] = fecha.split('-')
  return dia && mes && anio ? `${dia}/${mes}/${anio}` : fecha
}

function abrirCalendario(evento: MouseEvent) {
  const campo = evento.currentTarget as HTMLInputElement
  campo.showPicker?.()
}

function actualizarFechaFinMensual() {
  if (periodicidad.value !== 'mensual' || !fechaInicio.value) return
  const fin = new Date(`${fechaInicio.value}T00:00:00`)
  fin.setDate(fin.getDate() + mesesCantidad.value * 30 - 1)
  fechaFin.value = fin.toISOString().slice(0, 10)
}

function onFechaInicioChange() {
  if (fechaFin.value && fechaInicio.value && fechaFin.value < fechaInicio.value) {
    fechaFin.value = fechaInicio.value
  }
  actualizarFechaFinMensual()
}
async function cargarDatos() {
  cargando.value = true
  errorGeneral.value = ''
  try {
    const [persResp, comidasResp, cuposResp, tiposPersonalResp] = await Promise.all([
      buscarPersonal({ estado: 'activo', page: 1 }),
      listarTiposComida(),
      listarCupos(),
      listarTiposPersonal(),
    ])
    const tipos = tiposPersonalResp.data ?? []
    tipoPersonalFijoId.value = tipos.find((tipo: Opcion) => tipo.nombre.trim().toLocaleLowerCase('es') === 'personal fijo')?.id ?? null
    tipoResidenteId.value = tipos.find((tipo: Opcion) => tipo.nombre.trim().toLocaleLowerCase('es') === 'residente')?.id ?? null
    const restantes = await Promise.all(Array.from({ length: Math.max(0, persResp.data.paginacion.total_paginas - 1) }, (_, i) => buscarPersonal({ estado: 'activo', page: i + 2 })))
    personas.value = [...(persResp.data.personnel ?? []), ...restantes.flatMap((respuesta) => respuesta.data.personnel ?? [])]
    comidas.value = [...(comidasResp.data ?? [])].sort((a, b) =>
      ordenComidas.indexOf(a.nombre.trim().toLocaleLowerCase('es')) - ordenComidas.indexOf(b.nombre.trim().toLocaleLowerCase('es')),
    )

    // Inicializar mapa de cupos
    const cuposData = cuposResp.data.cupos ?? []
    cupos.value = {}
    for (const c of cuposData) {
      if (c.comida?.id) {
        cupos.value[c.comida.id] = c.cantidad
      }
    }

    // Inicializar selección vacía para cada persona
    const inicial: Record<number, Record<string, boolean>> = {}
    for (const p of personas.value) {
      const mapaPersona: Record<string, boolean> = {}
      for (const com of comidas.value) {
        mapaPersona[com.nombre.toLowerCase()] = false
      }
      inicial[p.id] = mapaPersona
    }
    seleccion.value = inicial

    // Por defecto fijar fecha sugerida mañana
    const manana = new Date()
    manana.setDate(manana.getDate() + 1)
    fechaUnica.value = manana.toISOString().slice(0, 10)
    fechaInicio.value = manana.toISOString().slice(0, 10)
    const finSemana = new Date(manana)
    finSemana.setDate(finSemana.getDate() + 7)
    fechaFin.value = finSemana.toISOString().slice(0, 10)
    actualizarFechaFinMensual()
  } catch (error: any) {
    errorGeneral.value = ''
    const detalle = error.response?.data?.error
    toast.error(detalle || 'No se pudieron cargar los datos del personal o cupos del sector.')
  } finally {
    cargando.value = false
  }
}

// Acciones masivas
function seleccionarComidaParaTodos(nombreComida: string, valor: boolean) {
  const c = nombreComida.toLowerCase()
  for (const p of personasDelTipo.value) {
    const mapa = seleccion.value[p.id] ?? {}
    mapa[c] = valor
    seleccion.value[p.id] = mapa
  }
}

function seleccionarTodasParaPersona(personaId: number) {
  if (!seleccion.value[personaId]) seleccion.value[personaId] = {}
  const valor = !comidas.value.every((com) => seleccion.value[personaId]?.[com.nombre.toLowerCase()])
  for (const com of comidas.value) {
    seleccion.value[personaId][com.nombre.toLowerCase()] = valor
  }
}

// Manejo de días excluidos
function agregarExcluido() {
  if (!diaExcluir.value) return
  if (!excluidos.value.includes(diaExcluir.value)) {
    excluidos.value.push(diaExcluir.value)
    excluidos.value.sort()
  }
  diaExcluir.value = ''
}

function quitarExcluido(fecha: string) {
  excluidos.value = excluidos.value.filter((f) => f !== fecha)
}

// Totales en vivo
const totalesSeleccion = computed(() => {
  const res: Record<string, number> = {}
  for (const com of comidas.value) {
    res[com.nombre.toLowerCase()] = 0
  }
  for (const p of personas.value) {
    for (const [com, sel] of Object.entries(seleccion.value[p.id] ?? {})) {
      if (sel) res[com] = (res[com] ?? 0) + 1
    }
  }
  return res
})

const totalesPorMenu = computed(() => {
  const res: Record<string, number> = {}
  for (const persona of personas.value) {
    const menu = persona.tipo_menu.nombre
    const cantidad = Object.values(seleccion.value[persona.id] ?? {}).filter(Boolean).length
    res[menu] = (res[menu] ?? 0) + cantidad
  }
  return res
})

const excepcionesPorComida = computed(() => {
  const res: Record<string, number> = {}
  for (const comida of comidas.value) {
    const total = totalesSeleccion.value[comida.nombre.toLowerCase()] ?? 0
    const cupo = cupos.value[comida.id]
    res[comida.nombre.toLowerCase()] = cupo === undefined ? 0 : Math.max(0, total - cupo)
  }
  return res
})

function personaEsExcepcion(persona: Persona, comida: Opcion): boolean {
  if (!seleccion.value[persona.id]?.[comida.nombre.toLowerCase()]) return false
  const cupo = cupos.value[comida.id]
  const seleccionadasAntes = personas.value.filter((item) =>
    item.id !== persona.id && seleccion.value[item.id]?.[comida.nombre.toLowerCase()],
  ).length
  return cupo !== undefined && seleccionadasAntes >= cupo
}

// Validación de corte en cliente
function fechaSuperaCorte(fechaStr: string): boolean {
  if (!fechaStr) return false
  const ahora = new Date()
  const fechaP = new Date(fechaStr + 'T00:00:00')
  const ayer = new Date(fechaP)
  ayer.setDate(ayer.getDate() - 1)

  const partes = horaCorte.value.split(':')
  const h = Number(partes[0] ?? '18')
  const m = Number(partes[1] ?? '0')
  ayer.setHours(h, m, 0, 0)

  return ahora > ayer
}

// Envío del pedido
async function enviarPedido() {
  errorGeneral.value = ''
  fechasEnConflicto.value = []
  personasExcluidas.value = []

  // Validar fechas
  if (periodicidad.value === 'diaria') {
    if (!fechaUnica.value) {
      toast.error('Indicá la fecha del pedido.')
      return
    }
    if (fechaSuperaCorte(fechaUnica.value)) {
      toast.error(`El pedido para la fecha ${fechaUnica.value} ya superó el horario de corte (${horaCorte.value} del día anterior).`)
      return
    }
  } else {
    if (!fechaInicio.value || !fechaFin.value) {
      toast.error('Indicá la fecha de inicio y fin del período.')
      return
    }
    if (fechaInicio.value > fechaFin.value) {
      toast.error('La fecha de inicio no puede ser posterior a la fecha de fin.')
      return
    }
    if (fechaSuperaCorte(fechaInicio.value)) {
      toast.error('El período inicia con fechas cuyo horario de corte ya venció.')
      return
    }
  }

  // Armar lista de personas con al menos una comida
  const personasPayload: Array<{ person_id: number; comidas: string[] }> = []
  for (const p of personas.value) {
    const sel = seleccion.value[p.id] ?? {}
    const comidasSel = Object.entries(sel)
      .filter(([, checked]) => checked)
      .map(([c]) => c)
    if (comidasSel.length > 0) {
      personasPayload.push({
        person_id: p.id,
        comidas: comidasSel,
      })
    }
  }

  if (personasPayload.length === 0) {
    toast.error('Seleccioná al menos una comida para alguna persona.')
    return
  }

  guardando.value = true
  const payload: any = {
    periodicidad: periodicidad.value,
    personas: personasPayload,
  }

  if (periodicidad.value === 'diaria') {
    payload.fecha = fechaUnica.value
  } else {
    payload.fecha_inicio = fechaInicio.value
    payload.fecha_fin = fechaFin.value
    if (excluidos.value.length > 0) {
      payload.excluidos = excluidos.value
    }
  }

  payloadPendiente.value = payload
  guardando.value = false
  paso.value = 'revision'
}

async function confirmarPedido() {
  if (!payloadPendiente.value || guardando.value) return
  guardando.value = true
  try {
    const respuesta = await crearPedido(payloadPendiente.value)
    resultadoCreacion.value = respuesta.data
    paso.value = 'resultado'
    toast.exito('Pedido registrado correctamente.')
  } catch (error) {
    const resultado = error as ApiError
    if (resultado.status === 409 && Array.isArray(resultado.errores?.fechas)) {
      fechasEnConflicto.value = resultado.errores.fechas as string[]
      errorGeneral.value = 'Ya existen pedidos registrados para las fechas indicadas.'
      toast.error('Conflicto: ya existen pedidos registrados para algunas de las fechas seleccionadas.')
    } else if (resultado.status === 409 && Array.isArray(resultado.errores?.conflictos)) {
      const conflictos = resultado.errores.conflictos as ConflictoPersona[]
      const idsExcluidos = new Set(conflictos.map((conflicto) => Number(conflicto.person_id)))
      const personasPayload = (payloadPendiente.value.personas ?? []) as Array<{ person_id: number; comidas: string[] }>
      const nuevasExcluidas = personasPayload
        .filter((persona) => idsExcluidos.has(persona.person_id))
        .map((persona) => {
          const ficha = personas.value.find((item) => item.id === persona.person_id)
          const comidasPersona = seleccion.value[persona.person_id]
          if (comidasPersona) {
            for (const comida of Object.keys(comidasPersona)) comidasPersona[comida] = false
          }
          return { id: persona.person_id, nombre: ficha ? `${ficha.apellido}, ${ficha.nombre}` : `Persona ${persona.person_id}` }
        })
      const excluidasIds = new Set(personasExcluidas.value.map((persona) => persona.id))
      personasExcluidas.value = [...personasExcluidas.value, ...nuevasExcluidas.filter((persona) => !excluidasIds.has(persona.id))]
      payloadPendiente.value = {
        ...payloadPendiente.value,
        personas: personasPayload.filter((persona) => !idsExcluidos.has(persona.person_id)),
      }
      errorGeneral.value = nuevasExcluidas.length
        ? 'Se excluyeron las personas en conflicto. Revisá la lista y confirmá el resto.'
        : 'No se pudo completar el pedido por un conflicto. Revisá la selección e intentá nuevamente.'
      toast.toast(errorGeneral.value, 'advertencia')
    } else {
      const msg = resultado.mensaje || 'No se pudo confirmar el pedido. Revisá el Histórico antes de volver a intentarlo.'
      errorGeneral.value = msg
      toast.error(msg)
    }
  } finally {
    guardando.value = false
  }
}

function volverAEditar() {
  guardando.value = false
  paso.value = 'edicion'
}

function irAlHistorico() {
  emit('creado')
}

onMounted(cargarDatos)
watch(periodicidad, () => {
  if (periodicidad.value === 'mensual') actualizarFechaFinMensual()
})
</script>

<template>
  <div class="formulario-pedido">
    <div v-if="paso === 'edicion'">
    <div class="encabezado">
      <div>
        <h2>Carga de Nuevo Pedido</h2>
        <p class="ayuda">
          Configurá la periodicidad, revisá los cupos de tu sector y asigná las comidas a tu personal.
        </p>
      </div>
      <div class="acciones-finales">
        <Button variant="red" size="touch" type="button" :disabled="guardando" @click="emit('cancelar')">Cancelar</Button>
        <Button variant="create" size="touch" type="button" :disabled="guardando || cargando" @click="enviarPedido">
          {{ guardando ? 'Registrando…' : 'Crear pedido' }}
        </Button>
      </div>
    </div>

    <div class="configuracion-pedido">
    <section class="panel seccion-fechas" aria-labelledby="fechas-titulo">
      <h3 id="fechas-titulo">Periodicidad y fechas</h3>

      <div class="periodicidad-radios">
        <label class="radio-label">
          <input v-model="periodicidad" type="radio" value="diaria" />
          <span>Diaria</span>
        </label>
        <label class="radio-label">
          <input v-model="periodicidad" type="radio" value="semanal" />
          <span>Semanal</span>
        </label>
        <label class="radio-label">
          <input v-model="periodicidad" type="radio" value="mensual" />
          <span>Mensual</span>
        </label>
      </div>

      <div class="fechas-campos">
        <div v-if="periodicidad === 'diaria'" class="campo">
          <Label for="fecha-unica">Fecha de entrega</Label>
          <Input id="fecha-unica" v-model="fechaUnica" type="date" lang="es-AR" :min="fechaMinima" class="control" @click="abrirCalendario" />
        </div>
        <template v-else>
          <div v-if="periodicidad !== 'mensual'" class="campo">
            <Label for="fecha-inicio">Fecha de inicio</Label>
            <Input id="fecha-inicio" v-model="fechaInicio" type="date" lang="es-AR" :min="fechaMinimaRango" class="control" @click="abrirCalendario" @input="onFechaInicioChange" />
          </div>
          <div v-if="periodicidad !== 'mensual'" class="campo">
            <Label for="fecha-fin">Fecha de fin</Label>
            <Input id="fecha-fin" v-model="fechaFin" type="date" lang="es-AR" :min="fechaInicio || fechaMinima" class="control" @click="abrirCalendario" @input="onFechaInicioChange" />
          </div>
          <template v-else>
            <div class="campo">
              <Label for="fecha-inicio-mensual">Fecha de inicio</Label>
              <Input id="fecha-inicio-mensual" v-model="fechaInicio" type="date" lang="es-AR" :min="fechaMinimaRango" class="control" @click="abrirCalendario" @input="actualizarFechaFinMensual" />
            </div>
            <div class="campo">
              <Label for="cantidad-meses">Cantidad de meses</Label>
              <Input id="cantidad-meses" v-model.number="mesesCantidad" type="number" min="1" max="12" class="control" @input="actualizarFechaFinMensual" />
            </div>
            <div class="campo">
              <Label for="fecha-fin-mensual">Fecha de fin calculada</Label>
              <Input id="fecha-fin-mensual" :model-value="fechaFin" type="date" lang="es-AR" class="control" readonly aria-readonly="true" />
            </div>
          </template>
        </template>
      </div>

      <!-- Exclusiones para semanal/mensual -->
      <div v-if="periodicidad !== 'diaria'" class="exclusiones-bloque">
        <Label for="dia-excluir">Excluir días puntuales (francos, feriados)</Label>
        <div class="exclusiones-input">
        <Input id="dia-excluir" v-model="diaExcluir" type="date" lang="es-AR" class="control" @click="abrirCalendario" />
          <Button variant="outline" type="button" @click="agregarExcluido">Excluir fecha</Button>
        </div>
        <div v-if="excluidos.length" class="excluidos-chips">
          <Chip v-for="f in excluidos" :key="f" variant="excluida" class="chip-excluido">
            {{ fechaVisible(f) }}
            <button type="button" aria-label="Quitar" @click="quitarExcluido(f)">&times;</button>
          </Chip>
        </div>
      </div>
    </section>

    <!-- Resumen de Cupos y Totales -->
    <section class="panel seccion-cupos" aria-labelledby="cupos-titulo">
      <h3 id="cupos-titulo">Cupos del sector y totales solicitados</h3>
      <div class="cupos-grid">
        <div v-for="com in comidas" :key="com.id" class="cupo-tarjeta">
          <div class="cupo-nombre">{{ com.nombre }}</div>
          <div class="cupo-valores">
            <span>Cupo: <strong>{{ cupos[com.id] ?? 'Sin límite' }}</strong></span>
            <span>Solicitadas: <strong>{{ totalesSeleccion[com.nombre.toLowerCase()] ?? 0 }}</strong></span>
          </div>
          <div
            v-if="cupos[com.id] !== undefined && (totalesSeleccion[com.nombre.toLowerCase()] ?? 0) > (cupos[com.id] ?? 0)"
            class="aviso-excepcion"
          >
            +{{ (totalesSeleccion[com.nombre.toLowerCase()] ?? 0) - (cupos[com.id] ?? 0) }} Excepción
          </div>
          <div class="prevision-linea">
            Previstas: {{ Math.min(totalesSeleccion[com.nombre.toLowerCase()] ?? 0, cupos[com.id] ?? Infinity) }} regulares ·
            {{ excepcionesPorComida[com.nombre.toLowerCase()] ?? 0 }} excepciones
          </div>
        </div>
      </div>
      <div class="prevision-resumen">
        <strong>Previsión por menú:</strong>
        <span v-for="(cantidad, menu) in totalesPorMenu" :key="menu">{{ menu }}: {{ cantidad }}</span>
      </div>
    </section>
    </div>

    <!-- Selección de Comensales y Comidas -->
    <div class="asignacion-encabezado">
      <h3 id="personas-titulo" class="titulo-personas">Asignación de viandas</h3>
    </div>
    <section class="panel seccion-personas" aria-labelledby="personas-titulo">
      <div class="personas-header">
        <div class="personas-herramientas">
          <div class="campo busqueda-pedido" role="search">
            <Label for="buscar-personal-pedido">Buscar personal</Label>
            <div class="busqueda-controles"><Input id="buscar-personal-pedido" v-model="busquedaPersonal" :sanitize="sanearBusqueda" class="control" type="search" placeholder="Nombre o DNI" autocomplete="off" /><Button variant="blue" size="touch" class="boton-limpiar" type="button" :disabled="!busquedaPersonal" @click="busquedaPersonal = ''">Limpiar</Button></div>
          </div>
          <div class="campo filtro-tipo">
            <Label for="filtro-tipo-pedido">Tipo de personal</Label>
            <Select v-model="filtroTipoPersonal">
              <SelectTrigger id="filtro-tipo-pedido" class="control"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="todos">Todos</SelectItem>
                <SelectItem v-if="tipoPersonalFijoId" :value="String(tipoPersonalFijoId)">Personal Fijo</SelectItem>
                <SelectItem v-if="tipoResidenteId" :value="String(tipoResidenteId)">Residente</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div class="acciones-masivas-global">
            <span class="ayuda">Asignar comida a todos:</span>
            <div class="botones-masivos">
              <Button variant="desayuno" size="touch" type="button" @click="seleccionarComidaParaTodos('desayuno', !comidaAsignadaATodos('desayuno'))">{{ comidaAsignadaATodos('desayuno') ? '−' : '+' }} Desayuno</Button>
              <Button variant="almuerzo" size="touch" type="button" @click="seleccionarComidaParaTodos('almuerzo', !comidaAsignadaATodos('almuerzo'))">{{ comidaAsignadaATodos('almuerzo') ? '−' : '+' }} Almuerzo</Button>
              <Button variant="merienda" size="touch" type="button" @click="seleccionarComidaParaTodos('merienda', !comidaAsignadaATodos('merienda'))">{{ comidaAsignadaATodos('merienda') ? '−' : '+' }} Merienda</Button>
              <Button variant="cena" size="touch" type="button" @click="seleccionarComidaParaTodos('cena', !comidaAsignadaATodos('cena'))">{{ comidaAsignadaATodos('cena') ? '−' : '+' }} Cena</Button>
            </div>
          </div>
        </div>
      </div>

      <CargandoIndicador v-if="cargando" texto="Cargando personal…" />
      <EstadoVacio
        v-else-if="!personas.length"
        titulo="No hay personal activo"
        descripcion="No se encontraron personas asignadas a tu sector."
      />
      <EstadoVacio
        v-else-if="!personasFiltradas.length"
        titulo="Sin coincidencias"
        descripcion="No hay personas que coincidan con el tipo de personal seleccionado o con la búsqueda ingresada."
      />
      <div v-else class="tabla-personas-wrapper">
        <table class="tabla-asignacion">
          <thead>
            <tr>
              <th>Personal</th>
              <th>Menú</th>
              <th v-for="com in comidas" :key="com.id" class="th-comida">
                {{ com.nombre }}
              </th>
              <th>Acción</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in personasPagina" :key="p.id" :class="{ 'fila-excepcion': comidas.some((com) => personaEsExcepcion(p, com)) }">
              <td data-label="Personal">
                <div class="persona-col">
                  <strong>{{ p.apellido }}, {{ p.nombre }}</strong>
                  <span class="persona-sub">DNI {{ p.dni }} · {{ p.tipo_personal.nombre }}</span>
                </div>
              </td>
              <td data-label="Menú">
                <Chip variant="menu">{{ p.tipo_menu.nombre }}</Chip>
              </td>
              <td v-for="com in comidas" :key="com.id" class="td-check" :data-label="com.nombre">
                <input
                  v-if="seleccion[p.id]"
                  v-model="(seleccion[p.id] as Record<string, boolean>)[com.nombre.toLowerCase()]"
                  type="checkbox"
                  class="checkbox-comida"
                  :aria-label="`${com.nombre} para ${p.nombre} ${p.apellido}`"
                />
                <span v-if="personaEsExcepcion(p, com)" class="marca-excepcion">Excepción prevista</span>
              </td>
              <td data-label="Acción">
                <Button variant="blue" size="sm" type="button" @click="seleccionarTodasParaPersona(p.id)">
                  Todas
                </Button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <nav v-if="totalPaginas > 1" class="paginacion" aria-label="Páginas del personal">
        <Button variant="outline" size="touch" type="button" :disabled="pagina <= 1" @click="pagina -= 1">Anterior</Button>
        <span>Página {{ pagina }} de {{ totalPaginas }}</span>
        <Button variant="outline" size="touch" type="button" :disabled="pagina >= totalPaginas" @click="pagina += 1">Siguiente</Button>
      </nav>
    </section>

    <!-- Avisos y Conflictos 409 -->
    <div v-if="fechasEnConflicto.length" class="alerta-conflicto" role="alert">
      <strong>Conflicto con pedidos existentes:</strong>
      <p>Ya existen pedidos para las siguientes fechas:</p>
      <ul>
        <li v-for="f in fechasEnConflicto" :key="f">{{ f }}</li>
      </ul>
      <p class="ayuda-conflicto">
        Podés consultar o editar estos pedidos existentes desde la pestaña <em>Histórico de Pedidos</em>.
      </p>
    </div>


    </div>
    <section v-else-if="paso === 'revision'" class="panel revision-pedido">
      <h2>Revisá tu pedido antes de confirmarlo</h2>
      <p class="ayuda">Se registrará un pedido por cada fecha incluida. Las fechas excluidas no se cargarán.</p>
      <dl class="revision-meta"><div><dt>Periodicidad</dt><dd>{{ payloadPendiente?.periodicidad }}</dd></div><div><dt>Período</dt><dd>{{ fechaVisible(payloadPendiente?.fecha ?? payloadPendiente?.fecha_inicio) }}<template v-if="payloadPendiente?.fecha_fin"> al {{ fechaVisible(payloadPendiente.fecha_fin) }}</template></dd></div><div v-if="excluidos.length"><dt>Fechas excluidas</dt><dd>{{ excluidos.map(fechaVisible).join(', ') }}</dd></div></dl>
      <div v-if="fechasEnConflicto.length || errorGeneral" class="alerta-conflicto" role="alert">
        <strong>{{ errorGeneral || 'Hay fechas que ya tienen pedidos.' }}</strong>
        <ul v-if="fechasEnConflicto.length"><li v-for="fecha in fechasEnConflicto" :key="fecha">{{ fechaVisible(fecha) }}</li></ul>
        <ul v-if="personasExcluidas.length" aria-label="Personas excluidas del pedido">
          <li v-for="persona in personasExcluidas" :key="persona.id">{{ persona.nombre }}</li>
        </ul>
        <p v-if="fechasEnConflicto.length">Volvé a editar la programación para quitar o revisar las fechas en conflicto.</p>
        <p v-else-if="!payloadPendiente?.personas?.length">No quedan personas para confirmar. Volvé a editar el pedido para realizar cambios.</p>
        <Button v-if="fechasEnConflicto.length" variant="outline" size="touch" type="button" @click="emit('creado')">Abrir histórico</Button>
      </div>
      <div class="revision-resumen"><div v-for="persona in personas.filter((p) => payloadPendiente?.personas?.some((item: any) => item.person_id === p.id))" :key="persona.id" class="revision-persona"><strong>{{ persona.apellido }}, {{ persona.nombre }}</strong><span>{{ payloadPendiente.personas.find((item: any) => item.person_id === persona.id)?.comidas.join(', ') }}</span></div></div>
      <div class="acciones-finales"><Button variant="red" size="touch" type="button" @click="volverAEditar">Volver a editar</Button><Button variant="create" size="touch" type="button" :disabled="guardando || !payloadPendiente?.personas?.length" @click="confirmarPedido">{{ guardando ? 'Confirmando…' : 'Confirmar pedido' }}</Button></div>
    </section>
    <section v-else class="panel resultado-pedido"><h2>Pedido registrado correctamente</h2><p class="ayuda">Condición asignada por comida</p><div v-for="pedido in resultadoCreacion?.pedidos ?? []" :key="pedido.id" class="resultado-fecha"><strong>{{ fechaVisible(pedido.fecha) }}</strong><Chip v-for="solicitud in pedido.solicitudes ?? []" :key="solicitud.id" :variant="solicitud.clasificacion === 'regular' ? 'regular' : 'excepcion'">{{ solicitud.tipo_comida?.nombre }}: {{ solicitud.clasificacion }}</Chip></div><div class="acciones-finales"><Button variant="create" size="touch" type="button" @click="irAlHistorico">Ir al histórico</Button></div></section>
  </div>
</template>

<style scoped>
.formulario-pedido { position: relative; display: grid; gap: 28px; }
.encabezado { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; }
.encabezado h2 { font-size: var(--text-heading-md); margin: 0; }
.ayuda { margin: 6px 0 0; color: var(--color-musgo-gris); font-size: var(--text-body-sm); }

.panel {
  display: grid;
  gap: 16px;
  padding: 20px;
  border: 1px solid var(--color-plata);
  border-radius: var(--radius-cards);
  background: var(--color-superficie);
}
.panel h3 { font-size: var(--text-heading-sm); margin: 0; color: var(--color-tinta); }

.configuracion-pedido { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 32px; align-items: stretch; margin-top: 15px; }
.seccion-fechas, .seccion-cupos { align-content: start; min-width: 0; }
.periodicidad-radios { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.radio-label { display: flex; align-items: center; justify-content: center; gap: 8px; min-height: 44px; padding: 8px; border: 1px solid var(--color-plata); border-radius: var(--radius-inputs); background: var(--color-brote); color: var(--color-tinta); font-weight: 500; cursor: pointer; }
.radio-label:has(input:checked) { border-color: var(--color-ludovica); background: color-mix(in srgb, var(--color-ludovica) 15%, var(--color-hueso)); }
.radio-label:has(input:focus-visible) { outline: 2px solid var(--color-menta); outline-offset: 2px; }
.radio-label input { position: absolute; width: 1px; height: 1px; opacity: 0; }
.fechas-campos { display: flex; flex-wrap: wrap; gap: 16px; }
.campo { display: grid; gap: 6px; flex: 1; min-width: 200px; }
.control { min-height: 44px; border-color: var(--color-piedra); }
.control[type='date']:not([readonly]) { cursor: pointer; }

.exclusiones-bloque { display: grid; gap: 8px; margin-top: 8px; }
.exclusiones-input { display: flex; gap: 10px; max-width: 380px; }
.excluidos-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; }
.chip-excluido :deep(button) {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 14px;
  font-weight: bold;
}

.cupos-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
.cupo-tarjeta {
  padding: 12px;
  background: var(--color-brote);
  border: 1px solid var(--color-plata);
  border-radius: var(--radius-cards);
  display: grid;
  gap: 6px;
}
.cupo-nombre { font-weight: 700; color: var(--color-tinta); font-size: 14px; text-transform: capitalize; }
.cupo-valores { display: flex; justify-content: space-between; font-size: 12px; color: var(--color-tinta); }
.cupo-valores { flex-wrap: wrap; gap: 4px 8px; }
.aviso-excepcion {
  font-size: 11px;
  font-weight: 700;
  color: var(--color-warning);
  background: color-mix(in srgb, var(--color-warning) 16%, var(--color-hueso));
  padding: 2px 6px;
  border-radius: var(--radius-pills);
  text-align: center;
}
.prevision-linea { font-size: 11px; color: var(--color-musgo-gris); }
.prevision-resumen {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  color: var(--color-tinta);
  font-size: var(--text-body-sm);
}
.prevision-resumen span { padding: 3px 8px; border-radius: var(--radius-pills); background: var(--color-niebla-menta); color: var(--color-bosque); }
.aclaracion-api { margin: 0; color: var(--color-musgo-gris); font-size: var(--text-caption); font-style: italic; }

.personas-header { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px; }
.personas-herramientas { display: flex; align-items: end; justify-content: flex-start; flex: 1; gap: 16px; flex-wrap: wrap; }
.titulo-personas { margin: 0 0 -8px; font-size: var(--text-body); }
.asignacion-encabezado { display: flex; align-items: center; }
.titulo-personas { justify-self: start; }
.asignacion-encabezado { margin-top: 17px; justify-content: space-between; flex-wrap: wrap; gap: 12px; }
.busqueda-pedido { flex: 1 1 280px; max-width: 460px; }
.filtro-tipo { flex: none; width: min(100%, 200px); }
.seccion-personas { margin-top: 25px; }
.busqueda-controles { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 8px; }
.boton-limpiar { padding-inline: 10px; }
.acciones-masivas-global { display: flex; flex-direction: column; align-items: center; gap: 8px; }
.acciones-masivas-global .ayuda { margin: 0; text-align: center; }
.botones-masivos { display: flex; justify-content: center; flex-wrap: wrap; gap: 6px; }

.tabla-personas-wrapper { border: 1px solid var(--color-plata); border-radius: var(--radius-cards); overflow-x: auto; }
.tabla-asignacion { width: 100%; table-layout: fixed; border-collapse: collapse; text-align: left; font-size: var(--text-body-sm); }
.tabla-asignacion th, .tabla-asignacion td { padding: 10px 14px; border-bottom: 1px solid var(--color-plata); }
.tabla-asignacion th { background: var(--color-brote); font-weight: 600; }
.th-comida, .td-check { text-align: center; }
.checkbox-comida { width: 18px; height: 18px; cursor: pointer; accent-color: var(--color-ludovica); }
.fila-excepcion { background: color-mix(in srgb, var(--color-warning) 10%, var(--color-hueso)); }
.marca-excepcion { display: block; margin-top: 3px; color: var(--color-warning); font-size: 10px; font-weight: 700; }
.persona-col { display: grid; }
.persona-sub { font-size: 11px; color: var(--color-musgo-gris); }
.paginacion { display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 14px; padding-top: 12px; }

.alerta-conflicto {
  padding: 16px;
  background: color-mix(in srgb, var(--color-error) 10%, var(--color-hueso));
  border-left: 4px solid var(--color-error);
  border-radius: 4px;
}
.alerta-conflicto ul { margin: 6px 0; padding-left: 20px; color: var(--color-error); font-weight: 600; }
.ayuda-conflicto { margin: 6px 0 0; font-size: 12px; color: var(--color-musgo-gris); }
.error-operacion { color: var(--color-error); margin: 0; font-weight: 500; }

.acciones-finales { display: flex; justify-content: center; gap: 12px; }
.asignacion-encabezado .acciones-finales button:first-child { background: #7f1d2d; color: #fff7fa; border-color: #3c0617; }
.asignacion-encabezado .acciones-finales button:last-child { background: #207272; color: #ffffff; border-color: #647777; }
.revision-pedido, .resultado-pedido { max-width: 900px; margin: 0 auto; }
.revision-meta { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 0; }
.revision-meta div, .revision-persona, .resultado-fecha { padding: 12px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-brote); }
.revision-meta dt { color: var(--color-musgo-gris); font-size: var(--text-caption); }
.revision-meta dd { margin: 4px 0 0; color: var(--color-tinta); font-weight: 700; }
.revision-resumen { display: grid; gap: 8px; max-height: 320px; overflow: auto; }
.revision-persona { display: flex; justify-content: space-between; gap: 16px; color: var(--color-tinta); }
.revision-persona span { color: var(--color-musgo-gris); }
.resultado-pedido { display: grid; gap: 14px; }
.resultado-fecha { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; color: var(--color-tinta); }

@media (max-width: 767px) {
  .encabezado { align-items: stretch; }
  .encabezado .acciones-finales { flex-wrap: wrap; }
  .asignacion-encabezado { align-items: center; }
  .asignacion-encabezado .acciones-finales { flex-wrap: wrap; }
  .titulo-personas { justify-self: start; }
}

@media (max-width: 767px) {
  .configuracion-pedido { grid-template-columns: minmax(0, 1fr); }
  .encabezado { flex-direction: column; align-items: stretch; }
  .personas-header, .personas-herramientas { flex-direction: column; align-items: stretch; }
  .busqueda-pedido { max-width: none; }
  .revision-meta { grid-template-columns: 1fr; }
  .revision-persona { flex-direction: column; gap: 4px; }
  .tabla-personas-wrapper { overflow: visible; border: 0; }
  .tabla-asignacion { display: block; }
  .tabla-asignacion thead { display: none; }
  .tabla-asignacion tbody { display: grid; gap: 10px; }
  .tabla-asignacion tbody tr {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
    padding: 12px;
    border: 1px solid var(--color-plata);
    border-radius: var(--radius-cards);
    background: var(--color-brote);
  }
  .tabla-asignacion td {
    display: flex;
    min-width: 0;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 0;
    border: 0;
    overflow-wrap: anywhere;
  }
  .tabla-asignacion td::before {
    content: attr(data-label);
    color: var(--color-musgo-gris);
    font-size: var(--text-caption);
    font-weight: 700;
  }
  .tabla-asignacion td:last-child { grid-column: 1 / -1; }
  .tabla-asignacion td:first-child { grid-column: 1; grid-row: 1; justify-content: flex-start; text-align: left; }
  .tabla-asignacion td:nth-child(2) { grid-column: 2; grid-row: 1; justify-content: flex-end; }
  .tabla-asignacion td:first-child::before,
  .tabla-asignacion td:nth-child(2)::before { display: none; }
  .tabla-asignacion td:nth-child(2) :deep(.chip) { max-width: 100%; white-space: normal; overflow-wrap: anywhere; }
  .tabla-asignacion .persona-col { min-width: 0; }
  .tabla-asignacion td:last-child { justify-content: center; }
  .tabla-asignacion td:last-child::before { display: none; }
  .tabla-asignacion td:last-child button { min-height: 48px; width: min(100%, 240px); }
  .tabla-asignacion .td-check { flex-wrap: wrap; }
  .tabla-asignacion .checkbox-comida { flex: 0 0 auto; width: 22px; height: 22px; }
}
</style>
