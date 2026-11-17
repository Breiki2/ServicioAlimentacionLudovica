<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import type { ApiError } from '@/api/http'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { generarAlmuerzosResidentes, listarPersonal, listarTiposPersonal } from '../services/autorizacionService'
import { validarPeriodo } from '../validarPeriodo'

interface Persona { id: number; dni: number; nombre: string; apellido: string }
interface TipoPersonal { id: number; nombre: string }
interface Omitido { person_id: number; nombre: string; apellido: string; fecha: string; motivo: string }
const residentes = ref<Persona[]>([])
const excluidos = ref<number[]>([])
const desde = ref('')
const hasta = ref('')
const error = ref('')
const cargando = ref(false)
const fallo = ref(false)
const vistaPrevia = ref(false)
const guardando = ref(false)
const errorGeneracion = ref('')
const resultado = ref<{ generados: number; omitidos: Omitido[] } | null>(null)
const incluidos = computed(() => residentes.value.filter((p) => !excluidos.value.includes(p.id)))

function hoyLocal() {
  const fecha = new Date()
  return `${fecha.getFullYear()}-${String(fecha.getMonth() + 1).padStart(2, '0')}-${String(fecha.getDate()).padStart(2, '0')}`
}

async function cargarResidentes() {
  cargando.value = true
  fallo.value = false
  try {
    const respuesta = await listarTiposPersonal()
    const tipo = (respuesta.data as TipoPersonal[]).find((t) => t.nombre.trim().toLocaleLowerCase('es') === 'residente')
    if (!tipo) throw new Error('No existe el tipo Residente')
    const personas: Persona[] = []
    let pagina = 1
    let totalPaginas = 1
    do {
      const listado = await listarPersonal({ tipo_personal_id: tipo.id, estado: 'activo', page: pagina })
      personas.push(...listado.data.personnel)
      totalPaginas = listado.data.paginacion.total_paginas
      pagina++
    } while (pagina <= totalPaginas)
    residentes.value = personas
    excluidos.value = []
    vistaPrevia.value = false
  } catch {
    fallo.value = true
  } finally {
    cargando.value = false
  }
}

function alternar(id: number) {
  excluidos.value = excluidos.value.includes(id) ? excluidos.value.filter((actual) => actual !== id) : [...excluidos.value, id]
  vistaPrevia.value = false
}

function revisar() {
  error.value = validarPeriodo(desde.value, hasta.value, hoyLocal())
  vistaPrevia.value = !error.value
}

async function confirmar() {
  if (guardando.value || !vistaPrevia.value) return
  error.value = validarPeriodo(desde.value, hasta.value, hoyLocal())
  if (error.value) return
  guardando.value = true
  errorGeneracion.value = ''
  try {
    const respuesta = await generarAlmuerzosResidentes({ fecha_inicio: desde.value, fecha_fin: hasta.value, excluidos: excluidos.value })
    resultado.value = respuesta.data
    vistaPrevia.value = false
  } catch (errorApi) {
    const api = errorApi as ApiError
    if (api.status === 400 || api.status === 409) {
      const detalles = Object.values(api.errores ?? {}).map((detalle) => typeof detalle === 'string' ? detalle : JSON.stringify(detalle))
      errorGeneracion.value = [api.mensaje, ...detalles].join(' ')
    }
  } finally {
    guardando.value = false
  }
}

onMounted(cargarResidentes)
</script>

<template>
  <section class="residentes" aria-labelledby="titulo-residentes">
    <header><Button as-child class="accion mb-4 min-h-12 px-6"><RouterLink to="/autorizacion" aria-label="Volver a Autorización">Volver</RouterLink></Button><h1 id="titulo-residentes">Almuerzos de residentes</h1><p>Seleccioná el período y las personas que no recibirán almuerzo.</p></header>
    <section class="panel" aria-labelledby="periodo"><h2 id="periodo">Período</h2>
      <div class="fechas">
        <div class="campo"><Label for="desde">Desde</Label><Input id="desde" v-model="desde" type="date" :min="hoyLocal()" class="control" :aria-invalid="!!error" :aria-describedby="error ? 'error-periodo' : undefined" @update:model-value="vistaPrevia = false" /></div>
        <div class="campo"><Label for="hasta">Hasta</Label><Input id="hasta" v-model="hasta" type="date" :min="desde || hoyLocal()" class="control" :aria-invalid="!!error" :aria-describedby="error ? 'error-periodo' : undefined" @update:model-value="vistaPrevia = false" /></div>
      </div><p v-if="error" id="error-periodo" class="error" role="alert">{{ error }}</p>
    </section>
    <section class="panel" aria-labelledby="personas"><h2 id="personas">Residentes activos</h2>
      <p v-if="cargando" role="status">Cargando residentes…</p>
      <div v-else-if="fallo" role="alert">No se pudieron cargar los residentes. <Button type="button" variant="outline" @click="cargarResidentes">Reintentar</Button></div>
      <p v-else-if="!residentes.length">No hay residentes activos.</p>
      <template v-else><p>Todos están incluidos inicialmente. Excluí a quienes no correspondan.</p><ul class="lista"><li v-for="persona in residentes" :key="persona.id"><span>{{ persona.apellido }}, {{ persona.nombre }} · DNI {{ persona.dni }}</span><Button type="button" variant="outline" :aria-pressed="excluidos.includes(persona.id)" :aria-label="`${excluidos.includes(persona.id) ? 'Volver a incluir' : 'Excluir'} a ${persona.nombre} ${persona.apellido}`" @click="alternar(persona.id)">{{ excluidos.includes(persona.id) ? 'Excluido · volver a incluir' : 'Excluir' }}</Button></li></ul><Button class="accion" type="button" @click="revisar">Revisar selección</Button></template>
    </section>
    <section v-if="vistaPrevia" class="panel" aria-labelledby="revision"><h2 id="revision">Revisión de la selección</h2><p>Desde {{ desde.split('-').reverse().join('/') }} hasta {{ hasta.split('-').reverse().join('/') }} · {{ incluidos.length }} residentes incluidos · {{ excluidos.length }} excluidos.</p><ul><li v-for="persona in incluidos" :key="persona.id">{{ persona.apellido }}, {{ persona.nombre }} · DNI {{ persona.dni }}</li></ul><p v-if="errorGeneracion" class="error" role="alert">{{ errorGeneracion }}</p><Button class="accion" type="button" :disabled="guardando" @click="confirmar">{{ guardando ? 'Generando…' : 'Confirmar generación' }}</Button></section>
    <section v-if="resultado" class="panel" aria-labelledby="resultado" role="status"><h2 id="resultado">Resultado</h2><p>Almuerzos generados: {{ resultado.generados }}. Omisiones: {{ resultado.omitidos.length }}.</p><ul><li v-for="omision in resultado.omitidos" :key="`${omision.person_id}-${omision.fecha}`">{{ omision.apellido }}, {{ omision.nombre }} · {{ omision.fecha.split('-').reverse().join('/') }}: {{ omision.motivo }}</li></ul></section>
  </section>
</template>

<style scoped>
.residentes { display: grid; gap: 24px; }
header h1 { margin-top: 12px; }
.panel { display: grid; gap: 16px; padding: 24px; border: 1px solid var(--color-piedra); border-radius: 12px; }
.fechas { display: flex; flex-wrap: wrap; gap: 16px; }
.campo { display: grid; gap: 8px; flex: 1 1 180px; }
.control, .lista button, .accion { min-height: 48px; }
.control { border-color: var(--color-piedra); }
.lista { display: grid; gap: 8px; padding: 0; list-style: none; }
.lista li { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; }
.accion { background: var(--color-ludovica); color: var(--color-hueso); }
.error { color: var(--color-error); }
@media (max-width: 767px) { .panel { padding: 16px; } }
</style>
