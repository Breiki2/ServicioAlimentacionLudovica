<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { ApiError } from '@/api/http'
import Chip from '@/components/Chip.vue'
import { Button } from '@/components/ui/button'
import { AlertDialog, AlertDialogContent, AlertDialogDescription, AlertDialogHeader, AlertDialogTitle } from '@/components/ui/alert-dialog'
import { useToast } from '@/composables/useToast'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { crearCupo, listarCupos, listarSectores, listarTiposComida, modificarCupo } from '../services/autorizacionService'
import { validarCupo } from '../validarCupo'
import ModuleHeader from '@/components/ModuleHeader.vue'
import SurfacePanel from '@/components/SurfacePanel.vue'

const comidasConColor = ['desayuno', 'almuerzo', 'merienda', 'cena'] as const

function colorComida(nombre: string) {
  return comidasConColor.find((comida) => comida === nombre.trim().toLocaleLowerCase('es'))
}

interface Opcion { id: number; nombre: string }
interface Sector extends Opcion { activo: boolean }
interface Cupo { id: number; sector: Sector; comida: Opcion; cantidad: number }
interface Listado { cupos: Cupo[]; pagina: number; total_paginas: number; total: number }

const sectores = ref<Sector[]>([])
const comidas = ref<Opcion[]>([])
const sectoresActivos = computed(() => sectores.value.filter((sector) => sector.activo))
const cupos = ref<Cupo[]>([])
const filtroSector = ref('todos')
const filtroComida = ref('todos')
const sector = ref('')
const comida = ref('')
const cantidad = ref<string | number>('')
const errores = ref<Record<string, string>>({})
const pagina = ref(1)
const totalPaginas = ref(1)
const total = ref(0)
const cargando = ref(false)
const catalogosCargando = ref(false)
const catalogosError = ref(false)
const listadoError = ref(false)
const guardando = ref(false)
const notificaciones = useToast()
const editando = ref<Cupo | null>(null)
const cantidadEditada = ref<string | number>('')
const cantidadEdicionValida = computed(() => Number.isSafeInteger(Number(cantidadEditada.value)) && Number(cantidadEditada.value) > 0)
const erroresEdicion = ref<Record<string, string>>({})
const guardandoEdicion = ref(false)
let consulta = 0

async function cargarCatalogos() {
  catalogosCargando.value = true
  catalogosError.value = false
  try {
    const [tipos, primera] = await Promise.all([listarTiposComida(), listarSectores({ estado: 'todos', page: 1 })])
    const todas: Sector[] = [...primera.data.sectores]
    for (let page = 2; page <= primera.data.total_paginas; page++) {
      const respuesta = await listarSectores({ estado: 'todos', page })
      todas.push(...respuesta.data.sectores)
    }
    comidas.value = tipos.data
    sectores.value = todas
  } catch {
    catalogosError.value = true
  } finally {
    catalogosCargando.value = false
  }
}

async function cargarCupos(nuevaPagina = 1) {
  const actual = ++consulta
  cargando.value = true
  listadoError.value = false
  try {
    const respuesta = await listarCupos({
      sector_id: filtroSector.value === 'todos' ? undefined : Number(filtroSector.value),
      tipo_comida_id: filtroComida.value === 'todos' ? undefined : Number(filtroComida.value),
      page: nuevaPagina,
    })
    if (actual !== consulta) return
    const datos: Listado = respuesta.data
    cupos.value = datos.cupos
    pagina.value = datos.pagina
    totalPaginas.value = datos.total_paginas
    total.value = datos.total
  } catch {
    if (actual === consulta) listadoError.value = true
  } finally {
    if (actual === consulta) cargando.value = false
  }
}

async function guardar() {
  if (guardando.value) return
  errores.value = validarCupo(sector.value, comida.value, cantidad.value, sectoresActivos.value.map((s) => s.id), comidas.value.map((c) => c.id))
  const numero = Number(cantidad.value)
  if (Object.keys(errores.value).length) return
  guardando.value = true
  try {
    const respuesta = await crearCupo({ sector_id: Number(sector.value), tipo_comida_id: Number(comida.value), cantidad: numero })
    const creado: Cupo = respuesta.data.cupo
    notificaciones.exito(`Cupo creado: ${creado.sector.nombre} · ${creado.comida.nombre} · ${creado.cantidad}.`)
    sector.value = ''
    comida.value = ''
    cantidad.value = ''
    await cargarCupos(1)
  } catch (error) {
    const api = error as ApiError
    if (api.status === 400 || api.status === 409) {
      for (const [campo, mensaje] of Object.entries(api.errores ?? {})) {
        errores.value[campo] = String(mensaje)
      }
      if (api.status === 409) {
        notificaciones.toast(api.mensaje, 'advertencia')
        await cargarCupos(pagina.value)
      } else if (!Object.keys(errores.value).length) {
        notificaciones.error(api.mensaje)
      }
    }
  } finally {
    guardando.value = false
  }
}

function editar(cupo: Cupo) {
  editando.value = cupo
  cantidadEditada.value = cupo.cantidad
  erroresEdicion.value = {}
}

async function guardarEdicion() {
  const cupo = editando.value
  if (!cupo || guardandoEdicion.value) return
  erroresEdicion.value = validarCupo(String(cupo.sector.id), String(cupo.comida.id), cantidadEditada.value, [cupo.sector.id], [cupo.comida.id])
  if (Object.keys(erroresEdicion.value).length) return
  guardandoEdicion.value = true
  try {
    const respuesta = await modificarCupo(cupo.id, {
      sector_id: cupo.sector.id,
      tipo_comida_id: cupo.comida.id,
      cantidad: Number(cantidadEditada.value),
    })
    const actualizado: Cupo = respuesta.data
    cupos.value = cupos.value.map((actual) => actual.id === actualizado.id ? actualizado : actual)
    editando.value = null
    notificaciones.exito(`Cupo actualizado: ${actualizado.sector.nombre} · ${actualizado.comida.nombre} · ${actualizado.cantidad}.`)
    await cargarCupos(pagina.value)
  } catch (error) {
    const api = error as ApiError
    if (api.status === 400 || api.status === 409) {
      for (const [campo, mensaje] of Object.entries(api.errores ?? {})) {
        erroresEdicion.value[campo] = String(mensaje)
      }
      if (api.status === 409) {
        notificaciones.toast(api.mensaje, 'advertencia')
        await cargarCupos(pagina.value)
      } else if (!Object.keys(erroresEdicion.value).length) {
        notificaciones.error(api.mensaje)
      }
    }
  } finally {
    guardandoEdicion.value = false
  }
}

onMounted(() => { void cargarCatalogos(); void cargarCupos() })
</script>

<template>
  <section class="cupos" aria-labelledby="titulo-cupos">
    <ModuleHeader title-id="titulo-cupos" eyebrow="Módulo Servicio de Alimentación" description="Consultá la capacidad asignada a cada sector y comida.">
      <template #title>Cupos de <em class="destacado">comidas</em></template>
    </ModuleHeader>
    <p v-if="catalogosCargando" role="status">Cargando sectores y comidas…</p>
    <div v-if="catalogosError" role="alert">No se pudieron cargar los sectores y comidas. <Button variant="blue" size="touch" type="button" @click="cargarCatalogos">Reintentar</Button></div>
    <SurfacePanel aria-labelledby="nuevo-cupo">
      <details class="crear-cupo"><summary id="nuevo-cupo">Asignar un cupo</summary>
      <form class="formulario" novalidate @submit.prevent="guardar">
        <div class="campo"><Label for="sector">Sector activo</Label><Select v-model="sector" :disabled="catalogosCargando || catalogosError"><SelectTrigger id="sector" class="control" :aria-invalid="!!errores.sector" :aria-describedby="errores.sector ? 'error-sector' : undefined"><SelectValue placeholder="Seleccioná un sector" /></SelectTrigger><SelectContent><SelectItem v-for="s in sectoresActivos" :key="s.id" :value="String(s.id)">{{ s.nombre }}</SelectItem></SelectContent></Select><p v-if="errores.sector" id="error-sector" class="error">{{ errores.sector }}</p></div>
        <div class="campo"><Label for="comida">Comida</Label><Select v-model="comida" :disabled="catalogosCargando || catalogosError"><SelectTrigger id="comida" class="control" :aria-invalid="!!errores.comida" :aria-describedby="errores.comida ? 'error-comida' : undefined"><SelectValue placeholder="Seleccioná una comida" /></SelectTrigger><SelectContent><SelectItem v-for="c in comidas" :key="c.id" :value="String(c.id)">{{ c.nombre }}</SelectItem></SelectContent></Select><p v-if="errores.comida" id="error-comida" class="error">{{ errores.comida }}</p></div>
        <div class="campo"><Label for="cantidad">Cantidad de comensales</Label><Input id="cantidad" v-model="cantidad" class="control" type="number" min="1" step="1" :aria-invalid="!!errores.cantidad" :aria-describedby="errores.cantidad ? 'error-cantidad' : undefined" /><p v-if="errores.cantidad" id="error-cantidad" class="error">{{ errores.cantidad }}</p></div>
        <Button variant="create" size="touch" type="submit" :disabled="guardando || catalogosCargando || catalogosError">{{ guardando ? 'Guardando…' : 'Crear cupo' }}</Button>
      </form>
      <p v-if="errores.general" class="error" role="alert">{{ errores.general }}</p>
      </details>
    </SurfacePanel>
    <SurfacePanel aria-labelledby="listado-cupos">
      <h2 id="listado-cupos">Cupos asignados</h2>
      <div class="filtros">
        <div class="campo"><Label for="filtro-sector">Sector</Label><Select v-model="filtroSector" :disabled="catalogosCargando || catalogosError" @update:model-value="cargarCupos(1)"><SelectTrigger id="filtro-sector" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todos los sectores</SelectItem><SelectItem v-for="s in sectores" :key="s.id" :value="String(s.id)">{{ s.nombre }}{{ s.activo ? '' : ' (inactivo)' }}</SelectItem></SelectContent></Select></div>
        <div class="campo"><Label for="filtro-comida">Comida</Label><Select v-model="filtroComida" :disabled="catalogosCargando || catalogosError" @update:model-value="cargarCupos(1)"><SelectTrigger id="filtro-comida" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todas las comidas</SelectItem><SelectItem v-for="c in comidas" :key="c.id" :value="String(c.id)">{{ c.nombre }}</SelectItem></SelectContent></Select></div>
      </div>
      <p v-if="cargando" role="status">Cargando cupos…</p>
      <div v-else-if="listadoError" role="alert">No se pudo cargar el listado. <Button variant="blue" size="touch" type="button" @click="cargarCupos(pagina)">Reintentar</Button></div>
      <p v-else-if="!cupos.length">No hay cupos para los filtros seleccionados.</p>
      <template v-else><Table class="tabla-cupos"><TableHeader><TableRow><TableHead>Sector</TableHead><TableHead>Comida</TableHead><TableHead>Cantidad de comensales</TableHead><TableHead class="accion">Acciones</TableHead></TableRow></TableHeader><TableBody><TableRow v-for="cupo in cupos" :key="cupo.id"><TableCell data-label="Sector"><Chip variant="sector">{{ cupo.sector.nombre }}{{ cupo.sector.activo ? '' : ' (inactivo)' }}</Chip></TableCell><TableCell data-label="Comida"><Chip :variant="colorComida(cupo.comida.nombre) ?? 'neutral'">{{ cupo.comida.nombre }}</Chip></TableCell><TableCell data-label="Cantidad de comensales">{{ cupo.cantidad }}</TableCell><TableCell data-label="Acciones" class="accion"><Button variant="blue" size="touch" type="button" :disabled="guardandoEdicion" :aria-label="`Modificar cupo de ${cupo.sector.nombre}, ${cupo.comida.nombre}`" @click="editar(cupo)">Modificar</Button></TableCell></TableRow></TableBody></Table><nav class="paginacion" aria-label="Páginas de cupos"><Button variant="outline" size="touch" type="button" :disabled="pagina <= 1" @click="cargarCupos(pagina - 1)">Anterior</Button><span>Página {{ pagina }} de {{ totalPaginas }} · {{ total }} cupos</span><Button variant="outline" size="touch" type="button" :disabled="pagina >= totalPaginas" @click="cargarCupos(pagina + 1)">Siguiente</Button></nav></template>
      <AlertDialog :open="!!editando" @update:open="(abierto) => { if (!abierto && !guardandoEdicion) editando = null }">
        <AlertDialogContent class="w-[calc(100%-2rem)] data-[size=default]:max-w-lg data-[size=default]:sm:max-w-lg">
          <template v-if="editando">
            <AlertDialogHeader>
              <AlertDialogTitle>Modificar cupo</AlertDialogTitle>
              <AlertDialogDescription>{{ editando.sector.nombre }}{{ editando.sector.activo ? '': ' (inactivo)' }} · {{ editando.comida.nombre }}</AlertDialogDescription>
            </AlertDialogHeader>
            <form class="edicion" novalidate @submit.prevent="guardarEdicion">
              <div class="campo"><Label for="cantidad-editada">Nueva cantidad de comensales</Label><Input id="cantidad-editada" v-model="cantidadEditada" class="control" type="number" inputmode="numeric" min="1" step="1" required :aria-invalid="!cantidadEdicionValida || !!erroresEdicion.cantidad" :aria-describedby="!cantidadEdicionValida || erroresEdicion.cantidad ? 'error-cantidad-editada' : undefined" /><p v-if="!cantidadEdicionValida || erroresEdicion.cantidad" id="error-cantidad-editada" class="error" role="alert">{{ !cantidadEdicionValida ? 'Ingresá un número entero mayor que cero.' : erroresEdicion.cantidad }}</p></div>
              <p v-if="erroresEdicion.general || erroresEdicion.sector || erroresEdicion.comida" class="error" role="alert">{{ erroresEdicion.general || erroresEdicion.sector || erroresEdicion.comida }}</p>
              <div class="edicion-acciones"><Button variant="red" size="touch" type="button" :disabled="guardandoEdicion" @click="editando = null">Cancelar</Button><Button variant="blue" size="touch" type="submit" :disabled="guardandoEdicion || !cantidadEdicionValida">{{ guardandoEdicion ? 'Guardando…' : 'Confirmar' }}</Button></div>
            </form>
          </template>
        </AlertDialogContent>
      </AlertDialog>
    </SurfacePanel>
  </section>
</template>

<style scoped>
.control { background-color: var(--color-input); }
.surface-panel { background: var(--color-input); }
.crear-cupo > summary { color: var(--color-bosque); font-size: var(--text-heading-sm); font-weight: 700; cursor: pointer; }
.crear-cupo[open] > summary { padding-bottom: 16px; border-bottom: 1px solid var(--color-plata); }
.crear-cupo .formulario { margin-top: 16px; }
.cupos { display: grid; gap: 24px; }
.formulario, .filtros { display: flex; flex-wrap: wrap; align-items: end; gap: 16px; }
.campo { display: grid; gap: 8px; flex: 1 1 180px; min-width: 0; }
.control { width: 100%; min-height: 48px; border-color: var(--color-piedra); }
.error { color: var(--color-error); margin: 0; }
:deep(table.tabla-cupos) { width: 100%; min-width: 560px; table-layout: fixed; }
:deep(.tabla-cupos th) { width: 25%; }
:deep(.tabla-cupos th:not(:last-child)), :deep(.tabla-cupos td:not(:last-child)) { text-align: center; }
.accion { text-align: right; }
.paginacion { display: flex; justify-content: center; align-items: center; flex-wrap: wrap; gap: 12px; }
.paginacion button { min-height: 48px; }
.edicion { display: grid; gap: 16px; }
.edicion-acciones { display: flex; flex-wrap: wrap; justify-content: center; gap: 12px; }
.edicion-acciones button { flex: 1 1 130px; }
.edicion p { margin: 0; }
.edicion button, td button { min-height: 48px; }
@media (max-width: 767px) {
  .formulario > button { width: 100%; }
  :deep(table.tabla-cupos) { display: block; min-width: 0; }
  :deep(.tabla-cupos thead) { display: none; }
  :deep(.tabla-cupos tbody) { display: grid; gap: 10px; }
  :deep(.tabla-cupos tbody tr) {
    display: grid;
    gap: 10px;
    padding: 12px;
    border: 1px solid var(--color-plata);
    border-radius: var(--radius-cards);
    background: var(--color-hueso);
  }
  :deep(.tabla-cupos tbody td) {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 0;
    text-align: right;
    white-space: normal;
  }
  :deep(.tabla-cupos tbody td::before) {
    content: attr(data-label);
    color: var(--color-musgo-gris);
    font-size: var(--text-body-sm);
    font-weight: 600;
    text-align: left;
  }
  :deep(.tabla-cupos .chip) { max-width: 65%; white-space: normal; overflow-wrap: anywhere; }
  :deep(.tabla-cupos .accion button) { width: 100%; }
  .paginacion { display: grid; grid-template-columns: 1fr 1fr; text-align: center; }
  .paginacion span { grid-column: 1 / -1; grid-row: 1; }
}
</style>
