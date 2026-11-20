<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import ListadoAutorizaciones from '../components/ListadoAutorizaciones.vue'
import FechaCalendario from '../components/FechaCalendario.vue'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { exportarAutorizaciones, listarSectores, listarTiposComida, listarTiposMenu } from '../services/autorizacionService'
import ModuleHeader from '@/components/ModuleHeader.vue'
import SurfacePanel from '@/components/SurfacePanel.vue'
import type { ApiError } from '@/api/http'
import { useToast } from '@/composables/useToast'

interface Opcion { id: number; nombre: string }
const sectores = ref<Opcion[]>([])
const comidas = ref<Opcion[]>([])
const menus = ref<Opcion[]>([])
const desde = ref('')
const hasta = ref('')
const sector = ref('todos')
const comida = ref('todos')
const menu = ref('todos')
const condicion = ref('todas')
const estado = ref('todos')
const error = ref('')
const rangoInvertido = computed(() => !!desde.value && !!hasta.value && hasta.value < desde.value)
const notificaciones = useToast()
watch([desde, hasta], () => { error.value = '' })
const exportando = ref(false)
const catalogosError = ref(false)
const cargando = ref(false)

async function cargarCatalogos() {
  cargando.value = true
  catalogosError.value = false
  try {
    const [tiposComida, tiposMenu, primera] = await Promise.all([listarTiposComida(), listarTiposMenu(), listarSectores({ estado: 'todos', page: 1 })])
    const todos: Opcion[] = [...primera.data.sectores]
    for (let page = 2; page <= primera.data.total_paginas; page++) {
      const respuesta = await listarSectores({ estado: 'todos', page })
      todos.push(...respuesta.data.sectores)
    }
    sectores.value = todos
    comidas.value = tiposComida.data
    menus.value = tiposMenu.data
  } catch {
    catalogosError.value = true
  } finally {
    cargando.value = false
  }
}

async function descargar(detalle: boolean) {
  if (exportando.value || rangoInvertido.value) return
  error.value = ''
  if (!desde.value || !hasta.value) {
    error.value = 'Indicá la fecha desde y la fecha hasta para exportar.'
    return
  }
  exportando.value = true
  try {
    const respuesta = await exportarAutorizaciones(detalle, {
      fecha_desde: desde.value, fecha_hasta: hasta.value,
      sector_id: sector.value === 'todos' ? undefined : Number(sector.value),
      tipo_comida_id: comida.value === 'todos' ? undefined : Number(comida.value),
      tipo_menu_id: menu.value === 'todos' ? undefined : Number(menu.value),
      estado: estado.value === 'todos' ? undefined : estado.value,
      condicion: condicion.value,
    })
    const url = URL.createObjectURL(respuesta.data)
    const enlace = document.createElement('a')
    enlace.href = url
    enlace.download = detalle ? 'autorizados.csv' : 'totales-autorizados.csv'
    enlace.click()
    URL.revokeObjectURL(url)
  } catch (causa) {
    const api = causa as ApiError
    if (api.status === 400 || api.status === 409) notificaciones.error(api.mensaje)
  } finally {
    exportando.value = false
  }
}
onMounted(cargarCatalogos)
</script>

<template>
  <section class="modulo" aria-labelledby="titulo-modulo">
    <ModuleHeader title-id="titulo-modulo" eyebrow="Módulo Servicio de Alimentación">
      <template #title>Autorización de <em class="destacado">pedidos</em></template>
    </ModuleHeader>
    <ListadoAutorizaciones />
    <SurfacePanel aria-labelledby="exportar-titulo">
      <details class="exportacion">
      <summary id="exportar-titulo">Exportar autorizaciones</summary>
      <p>Elegí un período y aplicá los filtros a ambos archivos.</p>
      <p v-if="catalogosError" role="alert">No se pudieron cargar los filtros. <Button variant="blue" size="touch" type="button" @click="cargarCatalogos">Reintentar</Button></p>
      <div class="filtros">
        <FechaCalendario id="desde" v-model="desde" etiqueta="Desde" :referencia="hasta" :disabled="exportando" :error-id="error && !desde ? 'error-exportacion' : undefined" />
        <FechaCalendario id="hasta" v-model="hasta" etiqueta="Hasta" :referencia="desde" :disabled="exportando" :error-id="rangoInvertido || (error && !hasta) ? 'error-exportacion' : undefined" />
        <div class="campo"><Label for="sector">Sector</Label><Select v-model="sector" :disabled="cargando || catalogosError"><SelectTrigger id="sector" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todos</SelectItem><SelectItem v-for="opcion in sectores" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem></SelectContent></Select></div>
        <div class="campo"><Label for="comida">Comida</Label><Select v-model="comida" :disabled="cargando || catalogosError"><SelectTrigger id="comida" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todas</SelectItem><SelectItem v-for="opcion in comidas" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem></SelectContent></Select></div>
        <div class="campo"><Label for="menu">Tipo de menú</Label><Select v-model="menu" :disabled="cargando || catalogosError"><SelectTrigger id="menu" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todos</SelectItem><SelectItem v-for="opcion in menus" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem></SelectContent></Select></div>
        <div class="campo"><Label for="condicion">Condición</Label><Select v-model="condicion"><SelectTrigger id="condicion" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todas">Todas</SelectItem><SelectItem value="regular">Regular</SelectItem><SelectItem value="excepcion">Excepción</SelectItem></SelectContent></Select></div>
        <div class="campo"><Label for="estado">Estado</Label><Select v-model="estado"><SelectTrigger id="estado" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todos</SelectItem><SelectItem value="confirmado">Confirmado</SelectItem><SelectItem value="autorizado">Autorizado</SelectItem><SelectItem value="rechazado">Rechazado</SelectItem></SelectContent></Select></div>
      </div>
      <p v-if="rangoInvertido || error" id="error-exportacion" class="error" role="alert">
        {{ rangoInvertido ? 'La fecha hasta no puede ser anterior a la fecha desde.' : error }}
      </p>
      <div class="acciones"><Button variant="blue" size="touch" type="button" :disabled="exportando || cargando || catalogosError || rangoInvertido" @click="descargar(true)">Descargar detalle CSV</Button><Button variant="blue" size="touch" type="button" :disabled="exportando || cargando || catalogosError || rangoInvertido" @click="descargar(false)">Descargar totales CSV</Button></div>
      </details>
    </SurfacePanel>
  </section>
</template>

<style scoped>
.filtros .control { background-color: var(--color-input); }
.surface-panel { background: var(--color-input); }
.modulo {
  display: grid;
  gap: 24px;
}
.filtros, .acciones { display: flex; flex-wrap: wrap; gap: 16px; }
.campo { display: grid; gap: 8px; flex: 1 1 180px; min-width: 0; }
.control { width: 100%; min-height: 48px; border-color: var(--color-piedra); }
.acciones .control { width: auto; }
.error { color: var(--color-error); }
.exportacion > summary { color: var(--color-bosque); font-size: var(--text-heading-sm); font-weight: 700; cursor: pointer; }
.exportacion[open] > summary { padding-bottom: 16px; border-bottom: 1px solid var(--color-plata); }
.exportacion > .filtros, .exportacion > .acciones { margin-top: 16px; }
@media (max-width: 767px) { .acciones { width: 100%; } }
</style>
