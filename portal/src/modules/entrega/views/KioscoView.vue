<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { useToast } from '@/composables/useToast'
import { buscarComidasAutorizadas, registrarEntrega } from '../services/entregaService'
import { listarSectores } from '@/modules/autorizacion/services/autorizacionService'

interface Comida { id: number; nombre: string }
interface Persona {
  id: number
  dni: number
  nombre: string
  apellido: string
  comidas: Array<{ solicitud_id: number; tipo_comida: Comida; tipo_menu: Comida; entregada: boolean }>
}
interface Sector { id: number; nombre: string; activo?: boolean }

const toast = useToast()
const busqueda = ref('')
const sector = ref('')
const sectores = ref<Sector[]>([])
const personas = ref<Persona[]>([])
const seleccion = ref<Record<number, number[]>>({})
const paso = ref<1 | 2 | 3 | 4>(1)
const responsableTipo = ref<'incluido' | 'tercero'>('incluido')
const responsableId = ref<number | null>(null)
const tercero = ref({ dni: '', nombre: '', apellido: '' })
const cargando = ref(false)
const confirmando = ref(false)
const error = ref('')
const teclaDni = (valor: string): void => {
  if (busqueda.value.length < 8) busqueda.value += valor
}
const borrarDni = (): void => { busqueda.value = busqueda.value.slice(0, -1) }
const limpiarDni = borrarDni
function soloTexto(valor: string): string { return valor.replace(/[^\p{L} .'’-]/gu, '') }
function soloDni(valor: string): string { return valor.replace(/\D/g, '').slice(0, 20) }

const personasSeleccionadas = computed(() => personas.value.filter((persona) => (seleccion.value[persona.id] ?? []).length))
const resumen = computed(() => personasSeleccionadas.value.flatMap((persona) =>
  (seleccion.value[persona.id] ?? []).map((comidaId) => ({
    persona,
    comida: persona.comidas.find((item) => item.tipo_comida.id === comidaId)?.tipo_comida,
    menu: persona.comidas.find((item) => item.tipo_comida.id === comidaId)?.tipo_menu,
  })),
))

async function cargarSectores(): Promise<void> {
  try {
    const primera = await listarSectores({ estado: 'todos', page: 1 })
    sectores.value = primera.data.sectores.filter((item: Sector) => item.activo !== false)
    const totalPaginas = primera.data.paginacion?.total_paginas ?? 1
    for (let pagina = 2; pagina <= totalPaginas; pagina += 1) {
      const respuesta = await listarSectores({ estado: 'todos', page: pagina })
      sectores.value.push(...respuesta.data.sectores.filter((item: Sector) => item.activo !== false))
    }
  } catch {
    toast.error('No se pudieron cargar los sectores disponibles.')
  }
}

async function buscar(): Promise<void> {
  error.value = ''
  if (!busqueda.value.trim() && !sector.value.trim()) {
    toast.error('Ingresá un DNI, nombre, apellido o sector.')
    return
  }
  cargando.value = true
  try {
    const params = /^\d+$/.test(busqueda.value.trim())
      ? { dni: busqueda.value.trim(), sector_id: sector.value ? Number(sector.value) : undefined }
      : { nombre: busqueda.value.trim(), sector_id: sector.value ? Number(sector.value) : undefined }
    const respuesta = await buscarComidasAutorizadas(params)
    const agrupadas = new Map<number, Persona>()
    for (const item of respuesta.data.comidas ?? []) {
      if (item.entregada) continue
      const persona = agrupadas.get(item.persona.id) ?? { ...item.persona, comidas: [] }
      persona.comidas.push(item)
      agrupadas.set(persona.id, persona)
    }
    personas.value = [...agrupadas.values()]
    seleccion.value = {}
    paso.value = 2
    if (!personas.value.length) toast.toast('No hay comidas autorizadas pendientes para esa búsqueda.')
  } catch (e: any) {
    error.value = e.response?.data?.error || 'No se pudo consultar las comidas autorizadas.'
    toast.error(error.value)
  } finally {
    cargando.value = false
  }
}

function alternarComida(personaId: number, comidaId: number): void {
  const actuales = seleccion.value[personaId] ?? []
  seleccion.value[personaId] = actuales.includes(comidaId)
    ? actuales.filter((id) => id !== comidaId)
    : [...actuales, comidaId]
}

function continuarResponsable(): void {
  if (!personasSeleccionadas.value.length) {
    toast.error('Seleccioná al menos una comida para entregar.')
    return
  }
  if (paso.value === 3 && responsableTipo.value === 'incluido' && !responsableId.value) {
    toast.error('Seleccioná quién retira las comidas.')
    return
  }
  paso.value = 3
}

function validarTercero(): boolean {
  tercero.value.dni = soloDni(tercero.value.dni)
  tercero.value.nombre = soloTexto(tercero.value.nombre)
  tercero.value.apellido = soloTexto(tercero.value.apellido)
  if (!/^\d{7,8}$/.test(tercero.value.dni)) { toast.error('El DNI del tercero debe tener entre 7 y 8 números.'); return false }
  if (!tercero.value.nombre.trim()) { toast.error('Completá el nombre del tercero.'); return false }
  if (!tercero.value.apellido.trim()) { toast.error('Completá el apellido del tercero.'); return false }
  return true
}

function irResumen(): void {
  if (responsableTipo.value === 'incluido' && !responsableId.value) {
    toast.error('Seleccioná quién retira las comidas.')
    return
  }
  if (responsableTipo.value === 'tercero' && !validarTercero()) return
  paso.value = 4
}

async function confirmar(): Promise<void> {
  if (confirmando.value) return
  confirmando.value = true
  try {
    const cuerpo: any = {
      personas: personasSeleccionadas.value.map((persona) => ({ personal_id: persona.id, comidas: seleccion.value[persona.id] })),
      responsable: responsableTipo.value === 'incluido'
        ? { personal_id: responsableId.value }
        : { dni: tercero.value.dni, nombre: tercero.value.nombre.trim(), apellido: tercero.value.apellido.trim() },
    }
    await registrarEntrega(cuerpo)
    toast.exito('Entrega registrada correctamente.')
    reiniciar()
  } catch (e: any) {
    const datos = e.response?.data
    const mensaje = e.response?.status === 409
      ? 'Una de las comidas ya fue entregada. Actualizá la búsqueda e intentá nuevamente.'
      : datos?.error || 'No se pudo registrar la entrega.'
    toast.error(mensaje)
    if (e.response?.status === 409) reiniciar()
  } finally {
    confirmando.value = false
  }
}

function reiniciar(): void {
  personas.value = []
  seleccion.value = {}
  responsableId.value = null
  tercero.value = { dni: '', nombre: '', apellido: '' }
  paso.value = 1
}

onMounted(cargarSectores)
</script>

<template>
  <section class="kiosco-entrega" aria-labelledby="titulo-kiosco">
    <header class="cabecera"><p class="ceja">Sector Comedor · Retiro</p><h1 id="titulo-kiosco">Entrega de comidas</h1><p>Buscá, seleccioná y confirmá el retiro.</p></header>
    <ol class="pasos" aria-label="Progreso del retiro">
      <li v-for="(texto, indice) in ['Buscar', 'Comidas', 'Responsable', 'Confirmar']" :key="texto" :class="{ activo: paso === indice + 1, completado: paso > indice + 1 }">{{ indice + 1 }}. {{ texto }}</li>
    </ol>

    <form v-if="paso === 1" class="panel" @submit.prevent="buscar">
      <h2>1. Buscar personas con comidas pendientes</h2>
      <p class="subtitulo-paso">Buscá por DNI o por Sector</p>
      <div class="busqueda-kiosco">
        <div class="campo-busqueda"><Label for="busqueda">DNI de la persona</Label><Input id="busqueda" v-model="busqueda" class="control dni-display" readonly inputmode="none" autocomplete="off" /></div>
        <div class="teclado" aria-label="Teclado numérico">
          <button v-for="tecla in ['1','2','3','4','5','6','7','8','9','0']" :key="tecla" type="button" @click="teclaDni(tecla)">{{ tecla }}</button>
          <button type="button" class="tecla-secundaria" @click="borrarDni">Borrar</button>
          <button type="button" class="tecla-secundaria" @click="limpiarDni">Limpiar</button>
        </div>
      <div class="sector-busqueda sector-debajo"><Label for="sector-select">Sector</Label><Select v-model="sector"><SelectTrigger id="sector-select" class="control selector-sector"><SelectValue placeholder="Todos los sectores" /></SelectTrigger><SelectContent><SelectItem value="todos">Todos los sectores</SelectItem><SelectItem v-for="item in sectores" :key="item.id" :value="String(item.id)">{{ item.nombre }}</SelectItem></SelectContent></Select></div>
      </div>
      <Button class="accion" type="submit" :disabled="cargando">{{ cargando ? 'Buscando…' : 'Buscar' }}</Button>
    </form>

    <section v-else-if="paso === 2" class="panel">
      <h2>2. Seleccionar comidas</h2>
      <div v-if="!personas.length" class="vacio">No hay personas con comidas pendientes.</div>
      <article v-for="persona in personas" :key="persona.id" class="persona">
        <div><strong>{{ persona.apellido }}, {{ persona.nombre }}</strong><span>DNI {{ persona.dni }}</span></div>
        <div class="comidas"><label v-for="item in persona.comidas" :key="item.solicitud_id" class="comida"><input type="checkbox" :checked="seleccion[persona.id]?.includes(item.tipo_comida.id)" @change="alternarComida(persona.id, item.tipo_comida.id)" /><span>{{ item.tipo_comida.nombre }} · {{ item.tipo_menu.nombre }}</span></label></div>
      </article>
      <div class="acciones"><Button variant="outline" type="button" @click="reiniciar">Nueva búsqueda</Button><Button class="accion" type="button" @click="continuarResponsable">Continuar</Button></div>
    </section>

    <section v-else-if="paso === 3" class="panel">
      <h2>3. Responsable del retiro</h2>
      <div class="opciones"><label><input v-model="responsableTipo" type="radio" value="incluido" /> Persona incluida</label><label><input v-model="responsableTipo" type="radio" value="tercero" /> Tercero</label></div>
      <Select v-if="responsableTipo === 'incluido'" v-model="responsableId"><SelectTrigger class="control selector-responsable"><SelectValue placeholder="Seleccioná una persona" /></SelectTrigger><SelectContent><SelectItem v-for="persona in personasSeleccionadas" :key="persona.id" :value="persona.id">{{ persona.apellido }}, {{ persona.nombre }}</SelectItem></SelectContent></Select>
      <div v-else class="campos"><div><Label for="tercero-dni">DNI</Label><Input id="tercero-dni" v-model="tercero.dni" class="control" inputmode="numeric" /></div><div><Label for="tercero-nombre">Nombre</Label><Input id="tercero-nombre" v-model="tercero.nombre" class="control" /></div><div><Label for="tercero-apellido">Apellido</Label><Input id="tercero-apellido" v-model="tercero.apellido" class="control" /></div></div>
      <div class="acciones"><Button variant="outline" type="button" @click="paso = 2">Atrás</Button><Button class="accion" type="button" @click="irResumen">Continuar</Button></div>
    </section>

    <section v-else class="panel">
      <h2>4. Revisar y confirmar retiro</h2>
      <p class="responsable-resumen">Retira: <strong>{{ responsableTipo === 'incluido' ? personas.find((p) => p.id === responsableId)?.nombre : `${tercero.nombre} ${tercero.apellido}` }}</strong></p>
      <ul class="resumen"><li v-for="item in resumen" :key="`${item.persona.id}-${item.comida?.id}`">{{ item.persona.apellido }}, {{ item.persona.nombre }} · {{ item.comida?.nombre }} · {{ item.menu?.nombre }}</li></ul>
      <div class="acciones"><Button variant="outline" type="button" @click="paso = 3">Atrás</Button><Button class="accion" type="button" :disabled="confirmando" @click="confirmar">{{ confirmando ? 'Confirmando…' : 'Confirmar entrega' }}</Button></div>
    </section>
  </section>
</template>

<style scoped>
.kiosco-entrega { display: grid; gap: 20px; max-width: 980px; margin: 0 auto; color: inherit; }
.cabecera h1 { margin: 0; font-size: clamp(30px, 5vw, 48px); }.cabecera p { margin: 6px 0 0; color: var(--color-musgo-gris); }.ceja { font-size: var(--text-caption); font-weight: 700; text-transform: uppercase; letter-spacing: .08em; }
.pasos { display: flex; gap: 8px; padding: 0; margin: 0; list-style: none; }.pasos li { flex: 1; padding: 10px; border-bottom: 2px solid var(--color-plata); color: var(--color-musgo-gris); font-size: var(--text-body-sm); }.pasos .activo { color: var(--color-tinta); border-color: var(--color-ludovica); font-weight: 700; }.pasos .completado { color: var(--color-success); border-color: var(--color-success); }
.panel { display: grid; gap: 18px; padding: 24px; background: var(--color-hueso); color: var(--color-tinta); border: 1px solid var(--color-plata); border-radius: var(--radius-cards); }.panel h2 { margin: 0; font-size: var(--text-heading-sm); }.campos { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; }.control { width: 100%; min-height: 46px; border-color: var(--color-piedra); }.accion { min-height: 48px; background: var(--color-ludovica); color: var(--color-hueso); }.acciones { display: flex; justify-content: flex-end; gap: 10px; flex-wrap: wrap; }
.busqueda-kiosco { display: grid; grid-template-columns: minmax(220px, 300px) minmax(340px, 420px); grid-template-rows: auto auto; gap: 0px 24px; align-items: start; }.campo-busqueda { grid-column: 1; grid-row: 1; }.sector-debajo { grid-column: 1; grid-row: 2; }.teclado { grid-column: 2; grid-row: 1 / span 2; }.ayuda-campo { margin: 6px 0 0; color: var(--color-musgo-gris); font-size: var(--text-caption); }.dni-display { margin-top: 10px; font-size: 24px; letter-spacing: .12em; text-align: center; background: var(--color-brote); }
.selector-sector { padding: 10px 14px; font-size: var(--text-body); background: var(--color-brote); color: var(--color-tinta); }
.sector-busqueda { display: grid; gap: 8px; width: min(100%, 300px);}
.busqueda-kiosco + .campos { display: none; }
.teclado { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }.teclado button { min-height: 56px; border: 1px solid var(--color-piedra); border-radius: var(--radius-inputs); background: var(--color-brote); color: var(--color-tinta); font-size: 20px; font-weight: 700; cursor: pointer; }.teclado button:hover, .teclado button:focus-visible { background: var(--color-rocio); border-color: var(--color-ludovica); }.teclado .tecla-secundaria { font-size: 13px; color: var(--color-error); }
.persona { display: grid; gap: 12px; padding: 14px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-brote); }.persona strong, .persona span { display: block; }.persona span { margin-top: 4px; color: var(--color-musgo-gris); font-size: var(--text-caption); }.comidas { display: flex; flex-wrap: wrap; gap: 10px; }.comida { display: flex; align-items: center; gap: 8px; min-height: 48px; padding: 8px 12px; border: 1px solid var(--color-plata); border-radius: var(--radius-pills); cursor: pointer; }.comida input { width: 18px; height: 18px; accent-color: var(--color-ludovica); }.opciones { display: flex; gap: 18px; flex-wrap: wrap; }.opciones label { display: flex; gap: 8px; align-items: center; min-height: 48px; }.resumen { display: grid; gap: 8px; margin: 0; padding-left: 20px; }.responsable-resumen { margin: 0; }.vacio { color: var(--color-musgo-gris); }
@media (max-width: 767px) { .pasos li { font-size: 11px; padding: 8px 4px; }.panel { padding: 18px; }.acciones > button { flex: 1; }.busqueda-kiosco { grid-template-columns: 1fr; }.teclado { max-width: 360px; width: 100%; margin: 0 auto; } }
</style>
