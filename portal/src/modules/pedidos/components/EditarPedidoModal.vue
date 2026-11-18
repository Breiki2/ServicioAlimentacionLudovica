<script setup lang="ts">
// HU-18: edición de un pedido confirmado (un día) antes del corte.
import { computed, onMounted, ref } from 'vue'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Checkbox } from '@/components/ui/checkbox'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import { buscarPersonal, listarTiposComida, modificarPedido } from '../services/pedidosService'
import type { ApiError } from '@/api/http'

interface Opcion { id: number; nombre: string }
interface Persona { id: number; dni: number; nombre: string; apellido: string; tipo_personal?: Opcion }
interface Conflicto { person_id: number; fecha: string; comida: string; sector?: string }

const props = defineProps<{ pedido: any }>()
const emit = defineEmits<{
  (e: 'cerrar'): void
  (e: 'guardado', detalle: any): void
  (e: 'conflicto', mensaje: string): void
}>()

const comidas = ref<Opcion[]>([])
const activos = ref<Persona[]>([])
const cargando = ref(true)
const errorCarga = ref('')
const guardando = ref(false)
const error = ref('')
const conflictos = ref<Conflicto[]>([])
const busqueda = ref('')

// Personas visibles en el editor: las del pedido y las que se agregan.
const visibles = ref<Persona[]>([])
// seleccion[persona_id][comida en minúsculas] = elegida
const seleccion = ref<Record<number, Record<string, boolean>>>({})

for (const sol of props.pedido.personas ?? []) {
  if (!visibles.value.some((p) => p.id === sol.persona.id)) visibles.value.push(sol.persona)
  seleccion.value[sol.persona.id] = { ...seleccion.value[sol.persona.id], [sol.comida.nombre.toLowerCase()]: true }
}

const resultados = computed(() => {
  const texto = busqueda.value.trim().toLocaleLowerCase()
  if (!texto) return []
  return activos.value
    .filter((p) => !visibles.value.some((v) => v.id === p.id))
    .filter((p) => `${p.apellido} ${p.nombre} ${p.dni}`.toLocaleLowerCase().includes(texto))
    .slice(0, 10)
})

const totalSeleccionadas = computed(() =>
  Object.values(seleccion.value).reduce((total, comidasPersona) => total + Object.values(comidasPersona).filter(Boolean).length, 0),
)

function nombrePersona(id: number) {
  const persona = visibles.value.find((p) => p.id === id)
  return persona ? `${persona.apellido}, ${persona.nombre}` : `Persona ${id}`
}

function fechaVisible(fecha: string) {
  const [anio, mes, dia] = fecha.slice(0, 10).split('-')
  return dia && mes && anio ? `${dia}/${mes}/${anio}` : fecha
}

function alternar(personaId: number, comida: string, valor: boolean) {
  seleccion.value[personaId] = { ...seleccion.value[personaId], [comida]: valor }
}

function agregar(persona: Persona) {
  visibles.value.push(persona)
  seleccion.value[persona.id] = {}
  busqueda.value = ''
}

async function cargar() {
  cargando.value = true
  errorCarga.value = ''
  try {
    const [comidasResp, primera] = await Promise.all([listarTiposComida(), buscarPersonal({ estado: 'activo', page: 1 })])
    const restantes = await Promise.all(
      Array.from({ length: Math.max(0, primera.data.paginacion.total_paginas - 1) }, (_, i) => buscarPersonal({ estado: 'activo', page: i + 2 })),
    )
    comidas.value = comidasResp.data ?? []
    activos.value = [...(primera.data.personnel ?? []), ...restantes.flatMap((r) => r.data.personnel ?? [])]
  } catch {
    errorCarga.value = 'No se pudo cargar el personal del sector.'
  } finally {
    cargando.value = false
  }
}

async function guardar() {
  error.value = ''
  conflictos.value = []
  const personas = Object.entries(seleccion.value)
    .map(([id, elegidas]) => ({ person_id: Number(id), comidas: Object.keys(elegidas).filter((c) => elegidas[c]) }))
    .filter((p) => p.comidas.length > 0)
  if (!personas.length) {
    error.value = 'Dejá al menos una comida seleccionada. Para retirar el pedido completo usá Eliminar.'
    return
  }
  guardando.value = true
  try {
    const respuesta = await modificarPedido(props.pedido.id, { fecha_modificacion: props.pedido.fecha_modificacion, personas })
    emit('guardado', respuesta.data)
  } catch (e) {
    const api = e as ApiError
    if (api.status === 409 && Array.isArray(api.errores?.conflictos)) {
      // Conflicto de personas (p. ej. residente pedido por otro sector): se corrige sin recargar.
      error.value = api.mensaje
      conflictos.value = api.errores.conflictos as Conflicto[]
    } else if (api.status === 409) {
      emit('conflicto', api.mensaje)
    } else if (api.status === 400) {
      error.value = [api.mensaje, ...Object.values(api.errores ?? {}).map(String)].join(' ')
    } else {
      error.value = api.mensaje || 'No se pudo guardar el pedido. Intentá nuevamente.'
    }
  } finally {
    guardando.value = false
  }
}

onMounted(cargar)
</script>

<template>
  <div class="modal-overlay" role="dialog" aria-modal="true" aria-labelledby="titulo-editar">
    <div class="modal-contenido">
      <header class="modal-header">
        <h3 id="titulo-editar">Editar pedido del {{ fechaVisible(pedido.fecha_pedido) }}</h3>
        <Button variant="outline" size="sm" type="button" :disabled="guardando" @click="emit('cerrar')">Cerrar</Button>
      </header>

      <div class="cuerpo">
        <p class="ayuda">Marcá las comidas de cada persona. El menú es el de su ficha y la condición Regular/Excepción la recalcula el sistema al guardar.</p>

        <CargandoIndicador v-if="cargando" texto="Cargando personal…" />
        <div v-else-if="errorCarga" class="aviso" role="alert">
          <span>{{ errorCarga }}</span>
          <Button variant="blue" size="touch" type="button" @click="cargar">Reintentar</Button>
        </div>
        <template v-else>
          <div class="campo">
            <Label for="buscar-agregar">Agregar persona (nombre, apellido o DNI)</Label>
            <Input id="buscar-agregar" v-model="busqueda" type="search" class="control" autocomplete="off" placeholder="Buscar personal fijo o residente" />
            <ul v-if="resultados.length" class="resultados" aria-label="Resultados de búsqueda">
              <li v-for="p in resultados" :key="p.id">
                <span>{{ p.apellido }}, {{ p.nombre }} · DNI {{ p.dni }}<template v-if="p.tipo_personal"> · {{ p.tipo_personal.nombre }}</template></span>
                <Button variant="blue" size="touch" type="button" @click="agregar(p)">Agregar</Button>
              </li>
            </ul>
            <p v-else-if="busqueda.trim()" class="ayuda" role="status">No hay personas activas que coincidan.</p>
          </div>

          <div class="tabla-contenedor">
            <table class="tabla">
              <caption class="sr-only">Comidas por persona del pedido</caption>
              <thead>
                <tr>
                  <th scope="col">Persona</th>
                  <th v-for="c in comidas" :key="c.id" scope="col">{{ c.nombre }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="p in visibles" :key="p.id">
                  <th scope="row">{{ p.apellido }}, {{ p.nombre }}<span class="dni">DNI {{ p.dni }}</span></th>
                  <td v-for="c in comidas" :key="c.id" :data-label="c.nombre">
                    <Checkbox
                      :id="`sel-${p.id}-${c.id}`"
                      class="casilla"
                      :model-value="!!seleccion[p.id]?.[c.nombre.toLowerCase()]"
                      :aria-label="`${c.nombre} para ${p.apellido}, ${p.nombre}`"
                      :disabled="guardando"
                      @update:model-value="(v) => alternar(p.id, c.nombre.toLowerCase(), v === true)"
                    />
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <div v-if="error" class="aviso" role="alert">
            <p>{{ error }}</p>
            <ul v-if="conflictos.length">
              <li v-for="(c, i) in conflictos" :key="i">
                {{ nombrePersona(c.person_id) }}: {{ c.comida }} del {{ fechaVisible(c.fecha) }}<template v-if="c.sector"> (ya pedida por {{ c.sector }})</template>
              </li>
            </ul>
          </div>
        </template>
      </div>

      <footer class="modal-footer">
        <span class="ayuda" role="status">{{ totalSeleccionadas }} comidas seleccionadas</span>
        <Button variant="outline" size="touch" type="button" :disabled="guardando" @click="emit('cerrar')">Cancelar</Button>
        <Button variant="create" size="touch" type="button" :disabled="guardando || cargando || !!errorCarga" @click="guardar">
          {{ guardando ? 'Guardando…' : 'Guardar cambios' }}
        </Button>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay { position: fixed; inset: 0; z-index: 50; display: grid; place-items: center; padding: 16px; background: rgba(10, 46, 44, 0.4); backdrop-filter: blur(2px); }
.modal-contenido { display: flex; flex-direction: column; width: 100%; max-width: 820px; max-height: 90vh; overflow: hidden; background: var(--color-hueso); border: 1px solid var(--color-plata); border-radius: var(--radius-cards); }
.modal-header { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 18px 24px; border-bottom: 1px solid var(--color-plata); }
.modal-header h3 { margin: 0; font-size: var(--text-heading-sm); color: var(--color-tinta); }
.cuerpo { display: grid; gap: 16px; padding: 24px; overflow-y: auto; }
.ayuda { margin: 0; color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.campo { display: grid; gap: 8px; }
.control { min-height: 48px; }
.resultados { display: grid; gap: 8px; margin: 0; padding: 0; list-style: none; }
.resultados li { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 8px 12px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); }
.tabla-contenedor { overflow-x: auto; }
.tabla { width: 100%; border-collapse: collapse; font-size: var(--text-body-sm); }
.tabla th, .tabla td { padding: 10px 12px; border-bottom: 1px solid var(--color-plata); text-align: center; }
.tabla th[scope='row'] { text-align: left; font-weight: 600; }
.dni { display: block; font-weight: 400; color: var(--color-musgo-gris); }
.casilla { width: 28px; height: 28px; }
.tabla td { min-width: 48px; height: 48px; }
.aviso { padding: 12px 16px; border-left: 4px solid var(--color-error); border-radius: 4px; color: var(--color-tinta); }
.aviso p { margin: 0; }
.modal-footer { display: flex; flex-wrap: wrap; align-items: center; justify-content: flex-end; gap: 12px; padding: 14px 24px; border-top: 1px solid var(--color-plata); }
.modal-footer .ayuda { margin-right: auto; }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
@media (max-width: 767px) {
  .modal-footer > button { flex: 1 1 100%; }
  .resultados li { flex-direction: column; align-items: stretch; }
}
</style>
