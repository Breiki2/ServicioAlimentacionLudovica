<script setup lang="ts">
import { onMounted, ref } from 'vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { exportarAutorizaciones, listarSectores, listarTiposComida, listarTiposMenu } from '../services/autorizacionService'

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
const rangoInvalido = ref(false)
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
  error.value = ''
  rangoInvalido.value = false
  if (!desde.value || !hasta.value || desde.value > hasta.value) {
    rangoInvalido.value = true
    error.value = 'Indicá un rango de fechas válido para exportar.'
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
  } catch {
    error.value = 'No se pudo exportar el archivo. Revisá los filtros e intentá de nuevo.'
  } finally {
    exportando.value = false
  }
}
onMounted(cargarCatalogos)
</script>

<template>
  <section class="modulo" aria-labelledby="titulo-modulo">
    <h1 id="titulo-modulo">Autorización de pedidos</h1>
    <RouterLink class="boton boton--secundario" to="/autorizacion/cupos">Gestionar cupos</RouterLink>
    <RouterLink class="boton boton--secundario" to="/autorizacion/residentes">Almuerzos de residentes</RouterLink>
    <section class="panel" aria-labelledby="exportar-titulo">
      <h2 id="exportar-titulo">Exportar autorizaciones</h2>
      <p>Elegí un período y aplicá los filtros a ambos archivos.</p>
      <p v-if="catalogosError" role="alert">No se pudieron cargar los filtros. <Button variant="outline" type="button" @click="cargarCatalogos">Reintentar</Button></p>
      <div class="filtros">
        <div class="campo"><Label for="desde">Desde</Label><Input id="desde" v-model="desde" class="control" type="date" :aria-invalid="rangoInvalido" :aria-describedby="rangoInvalido ? 'error-exportacion' : undefined" /></div>
        <div class="campo"><Label for="hasta">Hasta</Label><Input id="hasta" v-model="hasta" class="control" type="date" :aria-invalid="rangoInvalido" :aria-describedby="rangoInvalido ? 'error-exportacion' : undefined" /></div>
        <div class="campo"><Label for="sector">Sector</Label><Select v-model="sector" :disabled="cargando || catalogosError"><SelectTrigger id="sector" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todos</SelectItem><SelectItem v-for="opcion in sectores" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem></SelectContent></Select></div>
        <div class="campo"><Label for="comida">Comida</Label><Select v-model="comida" :disabled="cargando || catalogosError"><SelectTrigger id="comida" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todas</SelectItem><SelectItem v-for="opcion in comidas" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem></SelectContent></Select></div>
        <div class="campo"><Label for="menu">Tipo de menú</Label><Select v-model="menu" :disabled="cargando || catalogosError"><SelectTrigger id="menu" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todos</SelectItem><SelectItem v-for="opcion in menus" :key="opcion.id" :value="String(opcion.id)">{{ opcion.nombre }}</SelectItem></SelectContent></Select></div>
        <div class="campo"><Label for="condicion">Condición</Label><Select v-model="condicion"><SelectTrigger id="condicion" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todas">Todas</SelectItem><SelectItem value="regular">Regular</SelectItem><SelectItem value="excepcion">Excepción</SelectItem></SelectContent></Select></div>
        <div class="campo"><Label for="estado">Estado</Label><Select v-model="estado"><SelectTrigger id="estado" class="control"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="todos">Todos</SelectItem><SelectItem value="confirmado">Confirmado</SelectItem><SelectItem value="autorizado">Autorizado</SelectItem><SelectItem value="rechazado">Rechazado</SelectItem></SelectContent></Select></div>
      </div>
      <p v-if="error" id="error-exportacion" class="error" role="alert">{{ error }}</p>
      <div class="acciones"><Button class="accion" type="button" :disabled="exportando || cargando || catalogosError" @click="descargar(true)">Descargar detalle CSV</Button><Button variant="outline" class="control" type="button" :disabled="exportando || cargando || catalogosError" @click="descargar(false)">Descargar totales CSV</Button></div>
    </section>
    <EstadoVacio titulo="Módulo en construcción" descripcion="Vistas diaria y semanal, autorización nominada y masiva, rechazos y cupos." />
  </section>
</template>

<style scoped>
.modulo {
  display: grid;
  gap: 24px;
}
.panel { display: grid; gap: 16px; padding: 24px; border: 1px solid var(--color-piedra); border-radius: 12px; }
.filtros, .acciones { display: flex; flex-wrap: wrap; gap: 16px; }
.campo { display: grid; gap: 8px; flex: 1 1 180px; min-width: 0; }
.control { width: 100%; min-height: 48px; border-color: var(--color-piedra); }
.acciones .control { width: auto; }
.accion { min-height: 48px; background: var(--color-ludovica); color: var(--color-hueso); }
.error { color: var(--color-error); }
@media (max-width: 767px) { .panel { padding: 16px; } }
</style>
