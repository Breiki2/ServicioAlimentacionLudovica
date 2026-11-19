<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import type { ApiError } from '@/api/http'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '@/components/ui/alert-dialog'
import { Button } from '@/components/ui/button'
import { useToast } from '@/composables/useToast'
import FechaCalendario from '../components/FechaCalendario.vue'
import { formatearFecha } from '../periodos'
import { generarAlmuerzosResidentes, listarPersonal, listarTiposPersonal } from '../services/autorizacionService'
import { validarPeriodo } from '../validarPeriodo'
import ModuleHeader from '@/components/ModuleHeader.vue'
import SurfacePanel from '@/components/SurfacePanel.vue'

interface Persona { id: number; dni: number; nombre: string; apellido: string }
interface TipoPersonal { id: number; nombre: string }
interface Omitido { person_id: number; nombre: string; apellido: string; fecha: string; motivo: string }
const residentes = ref<Persona[]>([])
const excluidos = ref<number[]>([])
const desde = ref('')
const hasta = ref('')
const intentoRevision = ref(false)
const cargando = ref(false)
const fallo = ref(false)
const vistaPrevia = ref(false)
const guardando = ref(false)
const tituloRevision = ref<HTMLHeadingElement | null>(null)
const notificaciones = useToast()
const resultado = ref<{ generados: number; omitidos: Omitido[] } | null>(null)
const incluidos = computed(() => residentes.value.filter((p) => !excluidos.value.includes(p.id)))

const hoy = new Date().toLocaleDateString('sv', { timeZone: 'America/Argentina/Buenos_Aires' })
const errorPeriodo = computed(() => (intentoRevision.value || (desde.value && hasta.value))
  ? validarPeriodo(desde.value, hasta.value, hoy) : '')
watch([desde, hasta], () => { vistaPrevia.value = false })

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

async function revisar() {
  intentoRevision.value = true
  vistaPrevia.value = !errorPeriodo.value
  if (vistaPrevia.value) {
    await nextTick()
    tituloRevision.value?.focus()
  }
}

async function confirmar() {
  if (guardando.value || !vistaPrevia.value || errorPeriodo.value) return
  guardando.value = true
  try {
    const respuesta = await generarAlmuerzosResidentes({ fecha_inicio: desde.value, fecha_fin: hasta.value, excluidos: excluidos.value })
    resultado.value = respuesta.data
    vistaPrevia.value = false
    notificaciones.exito(`Almuerzos generados: ${respuesta.data.generados}.`)
  } catch (errorApi) {
    const api = errorApi as ApiError
    if (api.status === 400 || api.status === 409) {
      const detalles = Object.values(api.errores ?? {}).map((detalle) => typeof detalle === 'string' ? detalle : JSON.stringify(detalle))
      notificaciones.error([api.mensaje, ...detalles].join(' '))
    }
  } finally {
    guardando.value = false
  }
}

onMounted(cargarResidentes)
</script>

<template>
  <section class="residentes" aria-labelledby="titulo-residentes">
    <ModuleHeader title-id="titulo-residentes" eyebrow="Módulo Servicio de Alimentación" description="Seleccioná el período y las personas que no recibirán almuerzo.">
      <template #title>Almuerzos de <em class="destacado">residentes</em></template>
      <template #actions><Button as-child variant="red" size="touch"><RouterLink to="/autorizacion" aria-label="Volver a Autorizaciones">Volver</RouterLink></Button></template>
    </ModuleHeader>
    <SurfacePanel aria-labelledby="periodo"><h2 id="periodo">Período</h2>
      <div class="fechas">
        <FechaCalendario id="desde" v-model="desde" etiqueta="Desde" :minimo="hoy" :referencia="hasta" :disabled="guardando" :error-id="errorPeriodo && !desde ? 'error-periodo' : undefined" />
        <FechaCalendario id="hasta" v-model="hasta" etiqueta="Hasta" :minimo="hoy" :referencia="desde" :disabled="guardando" :error-id="errorPeriodo && (!hasta || hasta < desde) ? 'error-periodo' : undefined" />
      </div>
      <p v-if="errorPeriodo" id="error-periodo" class="error" role="alert">{{ errorPeriodo }}</p>
    </SurfacePanel>
    <SurfacePanel v-if="resultado" aria-labelledby="resultado">
      <h2 id="resultado">Resultado de la autorización</h2>
      <dl class="totales" aria-live="polite">
        <div><dt>Almuerzos autorizados</dt><dd>{{ resultado.generados }}</dd></div>
        <div><dt>Almuerzos omitidos</dt><dd>{{ resultado.omitidos.length }}</dd></div>
      </dl>
      <details v-if="resultado.omitidos.length">
        <summary class="resumen-lista">Ver almuerzos omitidos</summary>
        <ul class="detalle-lista">
          <li v-for="omision in resultado.omitidos" :key="`${omision.person_id}-${omision.fecha}`">
            <strong>{{ omision.apellido }}, {{ omision.nombre }}</strong>
            <time :datetime="omision.fecha">{{ formatearFecha(omision.fecha) }}</time>
            <span class="dato-secundario">{{ omision.motivo }}</span>
          </li>
        </ul>
      </details>
    </SurfacePanel>
    <SurfacePanel aria-labelledby="personas"><h2 id="personas">Residentes activos</h2>
      <p v-if="cargando" role="status">Cargando residentes…</p>
      <div v-else-if="fallo" role="alert">No se pudieron cargar los residentes. <Button type="button" variant="outline" size="touch" @click="cargarResidentes">Reintentar</Button></div>
      <p v-else-if="!residentes.length">No hay residentes activos.</p>
      <template v-else>
        <p>Todos están incluidos inicialmente. Excluí a quienes no correspondan.</p>
        <Button variant="blue" size="touch" type="button" class="justify-self-start" :disabled="guardando || (!!desde && !!hasta && !!errorPeriodo)" @click="revisar">Revisar selección</Button>
        <section v-if="vistaPrevia" class="revision" aria-labelledby="revision">
          <h3 id="revision" ref="tituloRevision" tabindex="-1">Revisión de la selección</h3>
          <p>{{ formatearFecha(desde) }} al {{ formatearFecha(hasta) }} · {{ incluidos.length }} {{ incluidos.length === 1 ? 'incluido' : 'incluidos' }} · {{ excluidos.length }} {{ excluidos.length === 1 ? 'excluido' : 'excluidos' }}</p>
          <details v-if="incluidos.length">
            <summary class="resumen-lista">Ver residentes incluidos</summary>
            <ul class="detalle-lista lista-incluidos">
              <li v-for="persona in incluidos" :key="persona.id">
                <strong>{{ persona.apellido }}, {{ persona.nombre }}</strong>
                <span class="dato-secundario">DNI {{ persona.dni }}</span>
              </li>
            </ul>
          </details>
          <AlertDialog>
            <AlertDialogTrigger as-child>
              <Button variant="blue" size="touch" type="button" class="justify-self-start" :disabled="guardando">
                {{ guardando ? 'Generando…' : 'Autorizar almuerzos' }}
              </Button>
            </AlertDialogTrigger>
            <AlertDialogContent class="w-[calc(100%-2rem)] max-h-[calc(100dvh-2rem)] grid-rows-[minmax(0,1fr)_auto]">
              <div class="min-h-0 min-w-0 space-y-4 overflow-y-auto">
                <AlertDialogHeader>
                  <AlertDialogTitle>¿Confirmar la autorización de almuerzos?</AlertDialogTitle>
                  <AlertDialogDescription>
                    Del {{ formatearFecha(desde) }} al {{ formatearFecha(hasta) }}.
                    Los almuerzos que ya estén asignados se informarán como omitidos.
                  </AlertDialogDescription>
                </AlertDialogHeader>
                <dl class="totales">
                  <div><dt>Residentes incluidos</dt><dd>{{ incluidos.length }}</dd></div>
                  <div><dt>Residentes excluidos</dt><dd>{{ excluidos.length }}</dd></div>
                </dl>
              </div>
              <AlertDialogFooter class="mx-0 mb-0 bg-transparent px-0 pb-0 sm:flex-wrap">
                <AlertDialogCancel size="touch">Volver a revisar</AlertDialogCancel>
                <AlertDialogAction variant="blue" size="touch" :disabled="guardando" @click="confirmar">Confirmar autorización</AlertDialogAction>
              </AlertDialogFooter>
            </AlertDialogContent>
          </AlertDialog>
        </section>
        <ul class="lista">
          <li v-for="persona in residentes" :key="persona.id">
            <span>{{ persona.apellido }}, {{ persona.nombre }} · DNI {{ persona.dni }}</span>
            <Button type="button" :variant="excluidos.includes(persona.id) ? 'blue' : 'destructive'" size="touch" class="accion-residente"
              :disabled="guardando" :aria-pressed="excluidos.includes(persona.id)"
              :aria-label="`${excluidos.includes(persona.id) ? 'Volver a incluir' : 'Excluir'} a ${persona.nombre} ${persona.apellido}`" @click="alternar(persona.id)"
            >{{ excluidos.includes(persona.id) ? 'Volver a incluir' : 'Excluir' }}</Button>
          </li>
        </ul>
      </template>
    </SurfacePanel>
  </section>
</template>

<style scoped>
.surface-panel { background: var(--color-brote); }
.residentes { display: grid; gap: 24px; }
.fechas { display: flex; flex-wrap: wrap; gap: 16px; }
.revision { display: grid; gap: 8px; padding: 16px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); }
.revision h3, .revision p { margin: 0; }
.resumen-lista { padding-block: 12px; font-weight: 600; cursor: pointer; }
.detalle-lista {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 220px), 1fr));
  gap: 8px; margin: 0 0 8px; padding: 0; list-style: none;
}
.detalle-lista li {
  display: grid; gap: 4px; padding: 12px; overflow-wrap: anywhere;
  border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-hueso);
}
.dato-secundario { color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.totales { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin: 0; }
.totales div { display: grid; gap: 4px; padding: 12px; border-radius: var(--radius-cards); background: var(--color-rocio); }
.totales dt { color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.totales dd { margin: 0; font-size: var(--text-heading-sm); font-weight: 700; font-variant-numeric: tabular-nums; }
.lista { display: grid; gap: 8px; padding: 0; list-style: none; }
.lista, .lista-incluidos { grid-template-columns: minmax(0, 1fr); }
.lista li { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; padding: 16px 20px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-brote); }
.lista li > span { overflow-wrap: anywhere; }
@media (min-width: 1025px) {
  .lista, .lista-incluidos { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.accion-residente { font-weight: 700; }
.accion-residente[aria-pressed='false'] { background-color: #b14d43; color: #fff; }
.accion-residente[aria-pressed='false']:hover { background-color: #a44339; }
.error { color: var(--color-error); }
</style>
