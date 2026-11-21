<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import Chip from '@/components/Chip.vue'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import EstadoPedido from '@/components/EstadoPedido.vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import DetallePedidoModal from './DetallePedidoModal.vue'
import EditarPedidoModal from './EditarPedidoModal.vue'
import type { ApiError } from '@/api/http'
import { eliminarPedido, listarPedidos, listarTiposComida, listarTiposMenu, obtenerPedido } from '../services/pedidosService'
import { useConfigStore } from '@/stores/config'
import { useToast } from '@/composables/useToast'

interface Opcion { id: number; nombre: string }
interface ComidaResumen {
  id: number
  nombre: string
  solicitudes: number
  regulares: number
  excepciones: number
}
interface PedidoItem {
  id: number
  fecha_pedido: string
  programacion_id: number | null
  sector_id: number
  usuario_id: number
  estado: { id: number; nombre: string }
  total_solicitudes: number
  comidas: ComidaResumen[]
}

const configStore = useConfigStore()
const toast = useToast()
const emit = defineEmits<{
  (e: 'nuevo'): void
  (e: 'editar', id: number): void
}>()

const pedidos = ref<PedidoItem[]>([])
const tiposMenu = ref<Opcion[]>([])
const tiposComida = ref<Opcion[]>([])
const cargando = ref(true)
const errorCarga = ref('')
const accionError = ref('')
const accionExito = ref('')

// Filtros
const fechaDesde = ref('')
const fechaHasta = ref('')
const filtroComida = ref('todos')
const filtroMenu = ref('todos')
const filtroEstado = ref('todos')
const pagina = ref(1)
const totalPaginas = ref(1)
const totalPedidos = ref(0)

function fechaVisible(fecha: string) {
  const [anio, mes, dia] = fecha.slice(0, 10).split('-')
  return dia && mes && anio ? `${dia}/${mes}/${anio}` : fecha
}

const pedidosVisibles = computed(() => {
  const agrupados = new Map<string, PedidoItem & { fechas: string[]; total_solicitudes: number }>()
  for (const pedido of pedidos.value) {
    const clave = pedido.programacion_id ? `programacion-${pedido.programacion_id}` : `pedido-${pedido.id}`
    const existente = agrupados.get(clave)
    if (existente) {
      existente.fechas.push(pedido.fecha_pedido)
      existente.total_solicitudes += pedido.total_solicitudes
      continue
    }
    agrupados.set(clave, { ...pedido, fechas: [pedido.fecha_pedido] })
  }
  for (const pedido of agrupados.values()) pedido.fechas.sort()
  const inicio = (pagina.value - 1) * (configStore.configuracion?.elementos_por_pagina ?? 10)
  return [...agrupados.values()].slice(inicio, inicio + (configStore.configuracion?.elementos_por_pagina ?? 10))
})

// Modal detalle
const modalAbierto = ref(false)
const cargandoDetalle = ref(false)
const errorDetalle = ref('')
const pedidoDetalle = ref<any | null>(null)
let estilosScrollAnteriores = { body: '', root: '' }
watch(modalAbierto, (abierto) => {
  if (abierto) {
    estilosScrollAnteriores = { body: document.body.style.overflow, root: document.documentElement.style.overflow }
    document.body.style.overflow = 'hidden'
    document.documentElement.style.overflow = 'hidden'
  } else {
    document.body.style.overflow = estilosScrollAnteriores.body
    document.documentElement.style.overflow = estilosScrollAnteriores.root
  }
})
onUnmounted(() => {
  if (modalAbierto.value) {
    document.body.style.overflow = estilosScrollAnteriores.body
    document.documentElement.style.overflow = estilosScrollAnteriores.root
  }
})

// Confirmar cancelación
const cancelandoId = ref<number | null>(null)
const confirmandoCancelacionId = ref<number | null>(null)

async function cargarCatalogos() {
  try {
    const [menus, comidas] = await Promise.all([listarTiposMenu(), listarTiposComida()])
    tiposMenu.value = menus.data
    tiposComida.value = comidas.data
  } catch {
    // Si falla catálogo, se puede seguir filtrando por fechas y estado
  }
}

async function cargar(nuevaPagina = pagina.value) {
  cargando.value = true
  errorCarga.value = ''
  accionError.value = ''
  try {
    const params: Record<string, string | number | undefined> = {
      page: 1,
      fecha_desde: fechaDesde.value || undefined,
      fecha_hasta: fechaHasta.value || undefined,
      tipo_comida_id: filtroComida.value === 'todos' ? undefined : Number(filtroComida.value),
      tipo_menu_id: filtroMenu.value === 'todos' ? undefined : Number(filtroMenu.value),
      estado: filtroEstado.value === 'todos' ? undefined : filtroEstado.value,
    }
    const respuesta = await listarPedidos(params)
    const datos = respuesta.data
    const restantes = await Promise.all(Array.from({ length: Math.max(0, datos.paginacion.total_paginas - 1) }, (_, i) => listarPedidos({ ...params, page: i + 2 })))
    pedidos.value = [...datos.pedidos, ...restantes.flatMap((respuesta) => respuesta.data.pedidos)]
    const grupos = new Set(pedidos.value.map((pedido) => pedido.programacion_id ? `programacion-${pedido.programacion_id}` : `pedido-${pedido.id}`)).size
    totalPaginas.value = Math.max(1, Math.ceil(grupos / (configStore.configuracion?.elementos_por_pagina ?? 10)))
    pagina.value = Math.min(nuevaPagina, totalPaginas.value)
    totalPedidos.value = grupos
  } catch {
    errorCarga.value = 'No se pudieron cargar los pedidos. Revisá los filtros e intentá nuevamente.'
  } finally {
    cargando.value = false
  }
}

function aplicarFiltros() {
  if (fechaDesde.value && fechaHasta.value && fechaDesde.value > fechaHasta.value) {
    errorCarga.value = 'La fecha desde no puede ser posterior a la fecha hasta.'
    return
  }
  void cargar(1)
}

function limpiarFiltros() {
  fechaDesde.value = ''
  fechaHasta.value = ''
  filtroComida.value = 'todos'
  filtroMenu.value = 'todos'
  filtroEstado.value = 'todos'
  void cargar(1)
}

async function verDetalle(id: number) {
  modalAbierto.value = true
  cargandoDetalle.value = true
  errorDetalle.value = ''
  pedidoDetalle.value = null
  try {
    const resp = await obtenerPedido(id)
    pedidoDetalle.value = resp.data
  } catch {
    errorDetalle.value = 'No se pudo obtener el detalle del pedido.'
  } finally {
    cargandoDetalle.value = false
  }
}

function esModificable(pedido: PedidoItem): boolean {
  if (pedido.estado.nombre.trim().toLowerCase() !== 'confirmado') return false
  const ahora = new Date()
  const fechaP = new Date(pedido.fecha_pedido + 'T00:00:00')
  const ayer = new Date(fechaP)
  ayer.setDate(ayer.getDate() - 1)
  
  const corteHora = configStore.configuracion?.hora_corte_pedidos ?? '18:00:00'
  const partes = corteHora.split(':')
  const h = Number(partes[0] ?? '18')
  const m = Number(partes[1] ?? '0')
  ayer.setHours(h, m, 0, 0)
  
  return ahora < ayer
}

async function cancelarPedido(id: number) {
  cancelandoId.value = id
  accionError.value = ''
  accionExito.value = ''
  try {
    await eliminarPedido(id)
    accionExito.value = 'Pedido cancelado correctamente.'
    toast.exito('Pedido cancelado correctamente.')
    confirmandoCancelacionId.value = null
    await cargar(pagina.value)
  } catch (error: any) {
    const msg = error.response?.data?.error || 'No se pudo cancelar el pedido.'
    accionError.value = msg
    toast.error(msg)
  } finally {
    cancelandoId.value = null
  }
}

// HU-18/19: edición y baja de un día desde el detalle.
const editando = ref(false)
const procesandoDetalle = ref(false)

function abrirEdicion() {
  editando.value = true
}

async function onEdicionGuardada(detalle: any) {
  editando.value = false
  pedidoDetalle.value = detalle
  toast.exito('Pedido actualizado. Revisá la condición de cada persona.')
  await cargar(pagina.value)
}

async function onEdicionConflicto(mensaje: string) {
  editando.value = false
  toast.error(mensaje)
  if (pedidoDetalle.value) await verDetalle(pedidoDetalle.value.id)
  void cargar(pagina.value)
}

async function eliminarDia(id: number) {
  procesandoDetalle.value = true
  try {
    await eliminarPedido(id, { alcance: 'dia' })
    toast.exito('Pedido eliminado correctamente.')
    modalAbierto.value = false
    await cargar(pagina.value)
  } catch (e) {
    const api = e as ApiError
    if (api.status === 409) {
      toast.error(api.mensaje)
      await verDetalle(id)
    } else if (api.status === 404) {
      modalAbierto.value = false
    }
    if (api.status === 404 || api.status === 409) void cargar(pagina.value)
  } finally {
    procesandoDetalle.value = false
  }
}

onMounted(async () => {
  await cargarCatalogos()
  await cargar(1)
})
</script>

<template>
  <div class="listado-pedidos">
    <div class="acciones-superiores">
      <div>
        <h2>Histórico de Pedidos</h2>
        <p class="ayuda">Consultá las solicitudes y el estado de entrega para tu sector.</p>
      </div>
      <Button variant="create" size="touch" type="button" @click="emit('nuevo')">Nuevo Pedido</Button>
    </div>

    <!-- Filtros -->
    <section class="filtros-panel" aria-label="Filtros de pedidos">
      <div class="grid-filtros">
        <div class="campo">
          <Label for="filtro-desde">Desde</Label>
          <Input id="filtro-desde" v-model="fechaDesde" type="date" lang="es-AR" class="control" />
        </div>
        <div class="campo">
          <Label for="filtro-hasta">Hasta</Label>
          <Input id="filtro-hasta" v-model="fechaHasta" type="date" lang="es-AR" class="control" />
        </div>
        <div class="campo">
          <Label for="filtro-estado">Estado</Label>
          <Select v-model="filtroEstado">
            <SelectTrigger id="filtro-estado" class="control"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="todos">Todos los estados</SelectItem>
              <SelectItem value="confirmado">Pendiente (Confirmado)</SelectItem>
              <SelectItem value="autorizado">Autorizado</SelectItem>
              <SelectItem value="rechazado">Rechazado</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div class="campo" v-if="tiposComida.length">
          <Label for="filtro-comida">Comida</Label>
          <Select v-model="filtroComida">
            <SelectTrigger id="filtro-comida" class="control"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="todos">Todas las comidas</SelectItem>
              <SelectItem v-for="c in tiposComida" :key="c.id" :value="String(c.id)">{{ c.nombre }}</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div class="campo" v-if="tiposMenu.length">
          <Label for="filtro-menu">Menú</Label>
          <Select v-model="filtroMenu">
            <SelectTrigger id="filtro-menu" class="control"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="todos">Todos los menús</SelectItem>
              <SelectItem v-for="m in tiposMenu" :key="m.id" :value="String(m.id)">{{ m.nombre }}</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>
      <div class="botones-filtros">
        <Button variant="blue" size="touch" type="button" :disabled="cargando" @click="aplicarFiltros">Filtrar</Button>
        <Button variant="outline" size="touch" type="button" :disabled="cargando" @click="limpiarFiltros">Limpiar</Button>
      </div>
    </section>

    <!-- Avisos -->
    <p v-if="accionExito" class="mensaje-exito" role="status">{{ accionExito }}</p>
    <p v-if="accionError" class="error-operacion" role="alert">{{ accionError }}</p>

    <!-- Contenido -->
    <CargandoIndicador v-if="cargando" texto="Cargando pedidos…" />
    <div v-else-if="errorCarga" class="aviso error" role="alert">
      <span>{{ errorCarga }}</span>
      <Button variant="blue" size="touch" type="button" @click="cargar(pagina)">Reintentar</Button>
    </div>
    <EstadoVacio
      v-else-if="!pedidos.length"
      titulo="No hay pedidos registrados"
      descripcion="No se encontraron pedidos con los filtros seleccionados o todavía no se realizaron solicitudes."
    />
    <div v-else class="pedidos-lista">
      <article v-for="ped in pedidosVisibles" :key="ped.id" class="pedido-tarjeta">
        <div class="pedido-info">
          <div class="pedido-fecha">
            <span class="dia-label">Fecha de entrega</span>
            <h3>{{ ped.fechas.length > 1 ? `${fechaVisible(ped.fechas[0] ?? ped.fecha_pedido)} al ${fechaVisible(ped.fechas[ped.fechas.length - 1] ?? ped.fecha_pedido)}` : fechaVisible(ped.fecha_pedido) }}</h3>
            <Chip v-if="ped.programacion_id" variant="periodica">Periódico</Chip>
          </div>
          <div class="pedido-estado">
            <EstadoPedido :estado="ped.estado.nombre" />
          </div>
          <div class="pedido-totales">
            <span class="total-viandas">{{ ped.total_solicitudes }} viandas</span>
          </div>
        </div>

        <div class="pedido-acciones">
          <template v-if="esModificable(ped)">
            <div v-if="confirmandoCancelacionId === ped.id" class="confirmar-box">
              <span>Confirmar cancelación</span>
              <Button
                variant="red"
                size="touch"
                type="button"
                :disabled="cancelandoId === ped.id"
                @click="cancelarPedido(ped.id)"
              >
                {{ cancelandoId === ped.id ? 'Cancelando…' : 'Cancelar' }}
              </Button>
              <Button variant="blue" size="touch" type="button" @click="confirmandoCancelacionId = null">
                Volver
              </Button>
            </div>
            <Button
              v-else
              variant="red"
              size="touch"
              type="button"
              class="boton-cancelar"
              @click="confirmandoCancelacionId = ped.id"
            >
              Cancelar pedido
            </Button>
          </template>

          <Button v-if="confirmandoCancelacionId !== ped.id" variant="blue" size="touch" type="button" @click="verDetalle(ped.id)">
            Ver detalle
          </Button>
        </div>
      </article>

      <nav v-if="totalPaginas > 1" class="paginacion" aria-label="Páginas de pedidos">
        <Button variant="outline" size="touch" type="button" :disabled="pagina <= 1 || cargando" @click="cargar(pagina - 1)">
          Anterior
        </Button>
        <span>Página {{ pagina }} de {{ totalPaginas }}</span>
        <Button variant="outline" size="touch" type="button" :disabled="pagina >= totalPaginas || cargando" @click="cargar(pagina + 1)">
          Siguiente
        </Button>
      </nav>
    </div>

    <!-- Modal Detalle -->
    <DetallePedidoModal
      :abierto="modalAbierto && !editando"
      :cargando="cargandoDetalle"
      :error="errorDetalle"
      :pedido="pedidoDetalle"
      :procesando="procesandoDetalle"
      @cerrar="modalAbierto = false"
      @cambiar-dia="verDetalle"
      @editar="abrirEdicion"
      @eliminar="eliminarDia"
    />
    <EditarPedidoModal
      v-if="modalAbierto && editando && pedidoDetalle"
      :pedido="pedidoDetalle"
      @cerrar="editando = false"
      @guardado="onEdicionGuardada"
      @conflicto="onEdicionConflicto"
    />
  </div>
</template>

<style scoped>
.listado-pedidos { display: grid; gap: 20px; }
.acciones-superiores { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; }
.acciones-superiores h2 { font-size: var(--text-heading-md); margin: 0; }
.ayuda { margin: 6px 0 0; color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.control { width: 100%; min-height: 44px; border-color: var(--color-piedra); }
.control[type='date'] { cursor: pointer; }

.filtros-panel {
  display: grid;
  gap: 16px;
  padding: 20px;
  border: 1px solid var(--color-plata);
  border-radius: var(--radius-cards);
  background: var(--color-superficie);
}
.grid-filtros {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 14px;
}
.campo { display: grid; align-content: start; gap: 6px; }
.botones-filtros { display: flex; gap: 10px; justify-content: center; }

.pedidos-lista { display: grid; gap: 12px; }
.pedido-tarjeta {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
  padding: 16px 20px;
  border: 1px solid var(--color-plata);
  border-radius: var(--radius-cards);
  background: var(--color-superficie);
}
.pedido-info {
  display: grid;
  grid-template-columns: minmax(190px, 1.1fr) minmax(130px, .7fr) minmax(120px, .6fr);
  align-items: center;
  gap: 20px;
}
.pedido-fecha, .pedido-estado, .pedido-totales { min-width: 0; }
.pedido-fecha h3 { margin: 2px 0 0; font-size: 16px; color: var(--color-tinta); }
.dia-label { font-size: var(--text-caption); color: var(--color-musgo-gris); text-transform: uppercase; font-weight: 700; }
.pedido-totales { display: grid; gap: 4px; }
.total-viandas { font-weight: 700; color: var(--color-tinta); font-size: var(--text-body-sm); }
.pedido-acciones { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: center; gap: 10px; container-type: inline-size; }
.pedido-acciones > button { box-sizing: border-box; width: 100%; min-width: 0; min-height: 48px; }
.pedido-acciones > .confirmar-box { grid-column: 1 / -1; }
.pedido-acciones > button:only-child { grid-column: 2; justify-self: end; }
.confirmar-box {
  display: grid;
  grid-template-columns: auto repeat(2, minmax(0, 1fr));
  align-items: center;
  gap: 8px;
  color: var(--color-tinta);
}
.confirmar-box > button { width: 100%; min-width: 0; }
.confirmar-box > span { font-size: var(--text-caption); white-space: nowrap; }
@container (max-width: 500px) {
  .confirmar-box { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .confirmar-box > span { display: none; }
}

.paginacion { display: flex; align-items: center; justify-content: center; gap: 14px; padding-top: 12px; }
.mensaje-exito { color: var(--color-success); margin: 0; }
.error-operacion { color: var(--color-error); margin: 0; }
.aviso.error { color: var(--color-error); display: flex; align-items: center; justify-content: space-between; }

@media (max-width: 767px) {
  .acciones-superiores { flex-direction: column; align-items: stretch; }
  .pedido-tarjeta { grid-template-columns: minmax(0, 1fr); }
  .pedido-tarjeta { padding: 12px; }
  .pedido-info { grid-template-columns: minmax(0, 1fr) auto auto; gap: 8px; }
  .pedido-fecha h3 { font-size: var(--text-body-sm); overflow-wrap: anywhere; }
  .pedido-estado { justify-self: center; }
  .pedido-totales { justify-items: end; }
  .pedido-acciones { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .pedido-acciones { justify-content: flex-start; flex-wrap: wrap; }
  .pedido-acciones > button:only-child { grid-column: 1 / -1; justify-self: stretch; }
}
</style>
