<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { CircleCheckIcon, CircleXIcon, ClockIcon, LockIcon, PackageCheckIcon } from '@lucide/vue'
import type { ApiError } from '@/api/http'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
import { Button } from '@/components/ui/button'
import EstadoPedido from '../components/EstadoPedido.vue'
import { formatearFecha } from '../periodos'
import { obtenerPedido } from '../services/autorizacionService'

interface Opcion { id: number; nombre: string }
interface Cantidad extends Opcion { cantidad: number }
export interface SolicitudDetalle {
  solicitud_id: number
  persona: { id: number; dni: number; nombre: string; apellido: string }
  tipo_menu: Opcion
  tipo_comida: Opcion
  condicion: 'regular' | 'excepcion' | null
  entregada: boolean
  autorizacion: { id: number; autorizada: boolean; fecha: string | null } | null
}
export interface PedidoDetalle {
  id: number
  fecha_pedido: string
  fecha_modificacion: string | null
  solo_lectura: boolean
  tiene_entregas: boolean
  sector: Opcion
  estado: Opcion
  comidas: Opcion[]
  solicitudes: SolicitudDetalle[]
  cantidades_pedidas: { total: number; por_comida: Cantidad[]; por_tipo_menu: Cantidad[] }
  cantidades_autorizadas: {
    total: number
    no_autorizadas: number
    pendientes: number
    por_comida: Cantidad[]
    por_tipo_menu: Cantidad[]
  }
}

// Orden del día, no alfabético: así se leen las columnas de comidas.
const ORDEN_COMIDAS = ['desayuno', 'almuerzo', 'merienda', 'cena']

const route = useRoute()
const pedido = ref<PedidoDetalle | null>(null)
const cargando = ref(true)
const error = ref<'no-existe' | 'sin-permiso' | 'general' | ''>('')

const comidas = computed(() =>
  [...(pedido.value?.comidas ?? [])].sort(
    (a, b) => posicionComida(a.nombre) - posicionComida(b.nombre),
  ),
)
/** Una fila por persona con su solicitud de cada comida (si la pidió). */
const personas = computed(() => {
  const filas = new Map<number, { persona: SolicitudDetalle['persona']; porComida: Record<number, SolicitudDetalle> }>()
  for (const solicitud of pedido.value?.solicitudes ?? []) {
    const fila = filas.get(solicitud.persona.id) ?? { persona: solicitud.persona, porComida: {} }
    fila.porComida[solicitud.tipo_comida.id] = solicitud
    filas.set(solicitud.persona.id, fila)
  }
  return [...filas.values()].sort((a, b) =>
    `${a.persona.apellido} ${a.persona.nombre}`.localeCompare(`${b.persona.apellido} ${b.persona.nombre}`, 'es'),
  )
})
const ordenarPorComida = (lista: Cantidad[]) =>
  [...lista].sort((a, b) => posicionComida(a.nombre) - posicionComida(b.nombre))

function posicionComida(nombre: string): number {
  const posicion = ORDEN_COMIDAS.indexOf(nombre.trim().toLowerCase())
  return posicion === -1 ? ORDEN_COMIDAS.length : posicion
}

function decision(solicitud: SolicitudDetalle) {
  if (!solicitud.autorizacion) return { texto: 'Pendiente', icono: ClockIcon, clase: 'decision--pendiente' }
  return solicitud.autorizacion.autorizada
    ? { texto: 'Autorizada', icono: CircleCheckIcon, clase: 'decision--autorizada' }
    : { texto: 'No autorizada', icono: CircleXIcon, clase: 'decision--no-autorizada' }
}

async function cargar() {
  cargando.value = true
  error.value = ''
  try {
    const respuesta = await obtenerPedido(Number(route.params.id))
    pedido.value = respuesta.data.pedido
  } catch (causa) {
    const status = (causa as ApiError).status
    error.value = status === 404 ? 'no-existe' : status === 403 ? 'sin-permiso' : 'general'
  } finally {
    cargando.value = false
  }
}

onMounted(cargar)
</script>

<template>
  <section class="detalle" aria-labelledby="titulo-detalle">
    <RouterLink class="volver" :to="{ name: 'autorizacion' }">← Volver al listado</RouterLink>

    <CargandoIndicador v-if="cargando" texto="Cargando el pedido…" />
    <EstadoVacio
      v-else-if="error === 'no-existe'"
      titulo="El pedido no existe"
      descripcion="Puede haber sido eliminado. Volvé al listado para elegir otro."
    />
    <p v-else-if="error === 'sin-permiso'" class="aviso aviso--error" role="alert">
      No tenés permisos para ver este pedido.
    </p>
    <p v-else-if="error" class="aviso aviso--error" role="alert">
      No se pudo cargar el pedido.
      <Button variant="outline" class="control-tactil" type="button" @click="cargar">Reintentar</Button>
    </p>

    <template v-else-if="pedido">
      <header class="cabecera">
        <h1 id="titulo-detalle">Pedido de {{ pedido.sector.nombre }}</h1>
        <p class="cabecera__fecha">{{ formatearFecha(pedido.fecha_pedido.slice(0, 10)) }}</p>
        <div><EstadoPedido :estado="pedido.estado.nombre" :solo-lectura="pedido.solo_lectura" /></div>
      </header>

      <p v-if="pedido.solo_lectura" class="aviso aviso--lectura" role="note">
        <LockIcon aria-hidden="true" /> Pedido de un día anterior: solo lectura.
      </p>
      <p v-if="pedido.tiene_entregas" class="aviso aviso--lectura" role="note">
        <PackageCheckIcon aria-hidden="true" /> Este pedido ya tiene comidas entregadas.
      </p>

      <div class="cantidades">
        <section class="bloque" aria-labelledby="titulo-pedido">
          <h2 id="titulo-pedido">Pedido</h2>
          <p class="bloque__total"><span>{{ pedido.cantidades_pedidas.total }}</span> comidas pedidas</p>
          <h3>Por comida</h3>
          <dl class="lista">
            <div v-for="item in ordenarPorComida(pedido.cantidades_pedidas.por_comida)" :key="item.id"><dt>{{ item.nombre }}</dt><dd>{{ item.cantidad }}</dd></div>
          </dl>
          <h3>Por tipo de menú</h3>
          <dl class="lista">
            <div v-for="item in pedido.cantidades_pedidas.por_tipo_menu" :key="item.id"><dt>{{ item.nombre }}</dt><dd>{{ item.cantidad }}</dd></div>
          </dl>
        </section>
        <section class="bloque bloque--autorizado" aria-labelledby="titulo-autorizado">
          <h2 id="titulo-autorizado">Autorizado</h2>
          <p class="bloque__total"><span>{{ pedido.cantidades_autorizadas.total }}</span> comidas autorizadas</p>
          <p class="bloque__detalle">
            {{ pedido.cantidades_autorizadas.no_autorizadas }} no autorizadas · {{ pedido.cantidades_autorizadas.pendientes }} pendientes de revisión
          </p>
          <h3>Por comida</h3>
          <dl class="lista">
            <div v-for="item in ordenarPorComida(pedido.cantidades_autorizadas.por_comida)" :key="item.id"><dt>{{ item.nombre }}</dt><dd>{{ item.cantidad }}</dd></div>
          </dl>
          <h3>Por tipo de menú</h3>
          <dl class="lista">
            <div v-for="item in pedido.cantidades_autorizadas.por_tipo_menu" :key="item.id"><dt>{{ item.nombre }}</dt><dd>{{ item.cantidad }}</dd></div>
          </dl>
        </section>
      </div>

      <section class="bloque" aria-labelledby="titulo-personas">
        <h2 id="titulo-personas">Personas y comidas</h2>
        <div class="tabla-contenedor">
          <table class="tabla">
            <caption class="visualmente-oculto">Solicitudes del pedido por persona y comida</caption>
            <thead>
              <tr>
                <th scope="col">Persona</th>
                <th v-for="comida in comidas" :key="comida.id" scope="col">{{ comida.nombre }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="fila in personas" :key="fila.persona.id">
                <th scope="row" data-etiqueta="Persona">
                  {{ fila.persona.apellido }}, {{ fila.persona.nombre }}
                  <span class="dni">DNI {{ fila.persona.dni }}</span>
                </th>
                <td v-for="comida in comidas" :key="comida.id" :data-etiqueta="comida.nombre">
                  <div v-if="fila.porComida[comida.id]" class="celda">
                    <span class="menu">{{ fila.porComida[comida.id]!.tipo_menu.nombre }}</span>
                    <span v-if="fila.porComida[comida.id]!.condicion" class="condicion" :class="`condicion--${fila.porComida[comida.id]!.condicion}`">
                      {{ fila.porComida[comida.id]!.condicion === 'excepcion' ? 'Excepción' : 'Regular' }}
                    </span>
                    <span class="decision" :class="decision(fila.porComida[comida.id]!).clase">
                      <component :is="decision(fila.porComida[comida.id]!).icono" aria-hidden="true" />{{ decision(fila.porComida[comida.id]!).texto }}
                    </span>
                    <span v-if="fila.porComida[comida.id]!.entregada" class="entregada">Entregada</span>
                  </div>
                  <span v-else class="no-pedida">—<span class="visualmente-oculto">No pedida</span></span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </section>
</template>

<style scoped>
.detalle { display: grid; gap: 20px; }
.volver { justify-self: start; display: inline-flex; align-items: center; min-height: 48px; color: var(--color-ludovica); font-weight: 600; }
.cabecera { display: grid; gap: 4px; }
.cabecera h1 { margin: 0; }
.cabecera__fecha { margin: 0; font-size: var(--text-subheading); color: var(--color-musgo-gris); }
.control-tactil { min-height: 48px; min-width: 48px; }
.aviso { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0; padding: 12px 16px; border-radius: 10px; }
.aviso svg { width: 18px; height: 18px; }
.aviso--lectura { background: var(--color-rocio); color: var(--color-bosque); }
.aviso--error { color: var(--color-error); }

.cantidades { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.bloque { display: grid; gap: 8px; align-content: start; padding: 20px; border: 1px solid var(--color-piedra); border-radius: 12px; }
.bloque--autorizado { border-color: var(--color-ludovica); }
.bloque h2 { margin: 0; font-size: var(--text-heading-sm); }
.bloque h3 { margin: 8px 0 0; font-size: var(--text-body-sm); color: var(--color-musgo-gris); }
.bloque__total { margin: 0; }
.bloque__total span { font-size: var(--text-heading); font-weight: 700; }
.bloque__detalle { margin: 0; color: var(--color-musgo-gris); }
.lista { display: grid; gap: 4px; margin: 0; }
.lista div { display: flex; justify-content: space-between; gap: 12px; padding: 4px 0; border-bottom: 1px solid var(--color-plata); }
.lista dd { margin: 0; font-weight: 700; }

.tabla-contenedor { overflow-x: auto; }
.tabla { width: 100%; border-collapse: collapse; }
.tabla th, .tabla td { padding: 12px 8px; border-bottom: 1px solid var(--color-plata); text-align: left; vertical-align: top; }
.tabla thead th { font-size: var(--text-body-sm); color: var(--color-musgo-gris); }
.tabla tbody th { font-weight: 600; }
.dni { display: block; font-weight: 400; font-size: var(--text-body-sm); color: var(--color-musgo-gris); }
.celda { display: flex; flex-wrap: wrap; gap: 4px; }
.condicion, .decision, .entregada {
  display: inline-flex; align-items: center; gap: 4px; padding: 2px 8px; border-radius: var(--radius-pills);
  font-size: var(--text-caption); font-weight: 600;
}
.condicion--regular { border: 1px solid var(--color-ludovica); color: var(--color-ludovica); }
.condicion--excepcion { border: 1px solid var(--color-error); color: var(--color-error); }
.decision svg { width: 14px; height: 14px; }
.decision--pendiente { background: var(--color-ambar); color: var(--color-pino); }
.decision--autorizada { background: var(--color-menta-palida); color: var(--color-success); }
.decision--no-autorizada { background: var(--color-rocio); color: var(--color-error); }
.entregada { border: 1px solid var(--color-piedra); color: var(--color-musgo-gris); }
.no-pedida { color: var(--color-piedra); }
.menu { flex-basis: 100%; font-size: var(--text-body-sm); }

@media (max-width: 767px) {
  .cantidades { grid-template-columns: 1fr; }
  .bloque { padding: 16px; }
  /* La tabla pasa a tarjetas por persona: cada comida muestra su encabezado. */
  .tabla thead { display: none; }
  .tabla tr { display: grid; gap: 6px; margin-bottom: 12px; padding: 12px; border: 1px solid var(--color-plata); border-radius: 10px; }
  .tabla tbody th, .tabla td { display: flex; gap: 8px; padding: 0; border: none; }
  .tabla td::before { content: attr(data-etiqueta) ':'; min-width: 88px; color: var(--color-musgo-gris); }
  .tabla tbody th { flex-direction: column; }
}
</style>
