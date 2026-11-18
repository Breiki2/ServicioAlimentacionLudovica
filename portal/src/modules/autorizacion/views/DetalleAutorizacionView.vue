<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { CircleCheckIcon, CircleXIcon, ClockIcon, LockIcon, PackageCheckIcon } from '@lucide/vue'
import type { ApiError } from '@/api/http'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '@/components/ui/alert-dialog'
import { Button } from '@/components/ui/button'
import { Checkbox } from '@/components/ui/checkbox'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { useMensajesStore } from '@/stores/mensajes'
import EstadoPedido from '../components/EstadoPedido.vue'
import { formatearFecha } from '../periodos'
import { autorizarPedido, obtenerPedido, rechazarPedido } from '../services/autorizacionService'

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
  motivo_rechazo: string | null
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
const mensajes = useMensajesStore()
const pedido = ref<PedidoDetalle | null>(null)
const cargando = ref(true)
const error = ref<'no-existe' | 'sin-permiso' | 'general' | ''>('')
/** Decisión elegida por solicitud: true autoriza, false no autoriza. */
const decisiones = ref<Record<number, boolean>>({})
const dialogoAbierto = ref(false)
const enviando = ref(false)
const errorEnvio = ref('')
const motivo = ref('')
const errorMotivo = ref('')
const dialogoRechazo = ref(false)
const MOTIVO_MIN = 3
const MOTIVO_MAX = 255

const estado = computed(() => pedido.value?.estado.nombre.trim().toLowerCase() ?? '')
// Pendientes de hoy o de fechas futuras: se autorizan o rechazan (la API lo vuelve a validar).
const pendiente = computed(() => !!pedido.value && !pedido.value.solo_lectura && estado.value === 'confirmado')
// Autorizados de hoy o futuro sin entregas: se pueden corregir.
const corregible = computed(() =>
  !!pedido.value && !pedido.value.solo_lectura && estado.value === 'autorizado' && !pedido.value.tiene_entregas,
)
/** Motivo por el que un pedido autorizado ya no admite corrección. */
const motivoSinCorreccion = computed(() => {
  if (!pedido.value || estado.value !== 'autorizado' || corregible.value) return ''
  return pedido.value.tiene_entregas
    ? 'La autorización no se puede corregir porque ya hay comidas entregadas.'
    : 'La autorización no se puede corregir porque el pedido es de un día anterior.'
})
const corrigiendo = ref(false)
const editando = computed(() => pendiente.value || (corregible.value && corrigiendo.value))
/** Totales de lo pedido contra lo que quedaría autorizado con las decisiones actuales. */
const resumenDecisiones = computed(() => {
  const porComida = new Map<string, { nombre: string; pedidas: number; aAutorizar: number }>()
  const porMenu = new Map<string, { nombre: string; pedidas: number; aAutorizar: number }>()
  let aAutorizar = 0
  for (const solicitud of pedido.value?.solicitudes ?? []) {
    const autoriza = decisiones.value[solicitud.solicitud_id] === true
    if (autoriza) aAutorizar++
    for (const [mapa, nombre] of [[porComida, solicitud.tipo_comida.nombre], [porMenu, solicitud.tipo_menu.nombre]] as const) {
      const fila = mapa.get(nombre) ?? { nombre, pedidas: 0, aAutorizar: 0 }
      fila.pedidas++
      if (autoriza) fila.aAutorizar++
      mapa.set(nombre, fila)
    }
  }
  return {
    pedidas: pedido.value?.solicitudes.length ?? 0,
    aAutorizar,
    porComida: [...porComida.values()].sort((a, b) => posicionComida(a.nombre) - posicionComida(b.nombre)),
    porMenu: [...porMenu.values()].sort((a, b) => a.nombre.localeCompare(b.nombre, 'es')),
  }
})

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

/** Parte de las decisiones vigentes (o "no autorizar" si la solicitud está pendiente). */
function reiniciarDecisiones() {
  decisiones.value = Object.fromEntries(
    (pedido.value?.solicitudes ?? []).map((s) => [s.solicitud_id, s.autorizacion?.autorizada ?? false]),
  )
  errorEnvio.value = ''
}

function cancelarCorreccion() {
  corrigiendo.value = false
  reiniciarDecisiones()
}

function marcar(filtro: (solicitud: SolicitudDetalle) => boolean, valor: boolean) {
  for (const solicitud of pedido.value?.solicitudes ?? []) {
    if (filtro(solicitud)) decisiones.value[solicitud.solicitud_id] = valor
  }
}

/** Autoriza todas las del grupo, o las quita si ya estaban todas autorizadas. */
function alternarGrupo(filtro: (solicitud: SolicitudDetalle) => boolean) {
  const grupo = (pedido.value?.solicitudes ?? []).filter(filtro)
  marcar(filtro, !grupo.every((s) => decisiones.value[s.solicitud_id]))
}

watch(() => resumenDecisiones.value.aAutorizar, (cantidad) => { if (cantidad > 0) errorEnvio.value = '' })

/** Sin ninguna comida marcada no se confirma: el rechazo total exige motivo. */
function solicitarAutorizacion() {
  errorEnvio.value = resumenDecisiones.value.aAutorizar > 0
    ? ''
    : corrigiendo.value
      ? 'Seleccioná al menos una comida.'
      : 'Seleccioná al menos una comida. Si no corresponde autorizar nada, usá Rechazar pedido.'
  if (!errorEnvio.value) dialogoAbierto.value = true
}

async function enviar() {
  if (!pedido.value || enviando.value) return
  enviando.value = true
  errorEnvio.value = ''
  try {
    const respuesta = await autorizarPedido(pedido.value.id, {
      fecha_modificacion: pedido.value.fecha_modificacion,
      solicitudes: pedido.value.solicitudes.map((s) => ({
        solicitud_id: s.solicitud_id,
        autorizada: decisiones.value[s.solicitud_id] === true,
      })),
    })
    pedido.value = respuesta.data.pedido
    reiniciarDecisiones()
    const cantidades = respuesta.data.pedido.cantidades_autorizadas
    const accion = corrigiendo.value ? 'Autorización corregida' : 'Autorización registrada'
    corrigiendo.value = false
    mensajes.mostrar('success', `${accion}: ${cantidades.total} de ${respuesta.data.pedido.cantidades_pedidas.total} comidas autorizadas.`)
  } catch (causa) {
    const api = causa as ApiError
    if (api.status === 409) {
      // El pedido cambió (otro usuario o el Jefe): se informa y se recarga la versión actual.
      mensajes.mostrar('warning', api.mensaje)
      corrigiendo.value = false
      await cargar()
    } else if (api.status === 400) {
      const errores = api.errores as Record<string, unknown> | null
      errorEnvio.value = typeof errores?.solicitudes === 'string' ? errores.solicitudes : api.mensaje
    }
  } finally {
    enviando.value = false
  }
}

/** Valida el motivo antes de pedir confirmación: sin motivo no se envía nada. */
function solicitarRechazo() {
  const texto = motivo.value.trim()
  errorMotivo.value = !texto
    ? 'Indicá el motivo del rechazo.'
    : texto.length < MOTIVO_MIN
      ? `El motivo debe tener al menos ${MOTIVO_MIN} caracteres.`
      : texto.length > MOTIVO_MAX
        ? `El motivo no puede superar ${MOTIVO_MAX} caracteres.`
        : ''
  if (!errorMotivo.value) dialogoRechazo.value = true
}

async function rechazar() {
  if (!pedido.value || enviando.value) return
  enviando.value = true
  try {
    const respuesta = await rechazarPedido(pedido.value.id, {
      motivo: motivo.value.trim(),
      fecha_modificacion: pedido.value.fecha_modificacion,
    })
    pedido.value = respuesta.data.pedido
    reiniciarDecisiones()
    motivo.value = ''
    mensajes.mostrar('success', 'El pedido fue rechazado.')
  } catch (causa) {
    const api = causa as ApiError
    if (api.status === 409) {
      mensajes.mostrar('warning', api.mensaje)
      await cargar()
    } else if (api.status === 400) {
      const errores = api.errores as Record<string, string> | null
      errorMotivo.value = errores?.motivo ?? api.mensaje
    }
  } finally {
    enviando.value = false
  }
}

async function cargar() {
  cargando.value = true
  error.value = ''
  try {
    const respuesta = await obtenerPedido(Number(route.params.id))
    pedido.value = respuesta.data.pedido
    reiniciarDecisiones()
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
      <p v-if="pedido.motivo_rechazo" class="aviso aviso--rechazo" role="note">
        <strong>Motivo del rechazo:</strong> {{ pedido.motivo_rechazo }}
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

      <p v-if="motivoSinCorreccion" class="aviso aviso--lectura" role="note">
        <LockIcon aria-hidden="true" /> {{ motivoSinCorreccion }}
      </p>
      <section v-if="corregible && !corrigiendo" class="bloque" aria-labelledby="titulo-corregir">
        <h2 id="titulo-corregir">Corregir autorización</h2>
        <p class="ayuda">Podés cambiar las decisiones mientras no haya entregas. Lo pedido no se modifica y cada cambio queda registrado con tu usuario, la fecha y la hora.</p>
        <Button variant="outline" class="control-tactil" type="button" @click="corrigiendo = true">Corregir autorización</Button>
      </section>

      <section v-if="editando" class="bloque bloque--decision" aria-labelledby="titulo-autorizar">
        <h2 id="titulo-autorizar">{{ corrigiendo ? 'Corregir decisiones' : 'Autorizar solicitudes' }}</h2>
        <p class="ayuda">Marcá en la tabla qué comidas se autorizan, o usá un acceso rápido. Las que queden sin marcar se registran como no autorizadas.</p>
        <div class="acciones" role="group" aria-label="Accesos rápidos">
          <Button variant="outline" class="control-tactil" type="button" :disabled="enviando" @click="marcar((s) => s.condicion === 'regular', true)">Autorizar regulares</Button>
          <Button variant="outline" class="control-tactil" type="button" :disabled="enviando" @click="marcar(() => true, true)">Autorizar pedido completo</Button>
          <Button variant="outline" class="control-tactil" type="button" :disabled="enviando" @click="marcar(() => true, false)">Desmarcar todo</Button>
        </div>
        <div class="resumen-decision">
          <p class="bloque__total" aria-live="polite"><span>{{ resumenDecisiones.aAutorizar }}</span> de {{ resumenDecisiones.pedidas }} comidas pedidas quedarían autorizadas</p>
          <div class="resumen-decision__tablas">
            <table v-for="grupo in [{ titulo: 'Comida', filas: resumenDecisiones.porComida }, { titulo: 'Tipo de menú', filas: resumenDecisiones.porMenu }]" :key="grupo.titulo" class="tabla tabla--compacta">
              <caption class="visualmente-oculto">Pedidas y a autorizar por {{ grupo.titulo.toLowerCase() }}</caption>
              <thead><tr><th scope="col">{{ grupo.titulo }}</th><th scope="col">Pedidas</th><th scope="col">A autorizar</th></tr></thead>
              <tbody>
                <tr v-for="fila in grupo.filas" :key="fila.nombre">
                  <th scope="row">{{ fila.nombre }}</th><td>{{ fila.pedidas }}</td><td>{{ fila.aAutorizar }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
        <p v-if="errorEnvio" id="error-envio" class="aviso aviso--error" role="alert">{{ errorEnvio }}</p>
        <div class="acciones">
          <Button class="control-tactil confirmar" type="button" :disabled="enviando" :aria-describedby="errorEnvio ? 'error-envio' : undefined" @click="solicitarAutorizacion">
            {{ enviando ? 'Registrando…' : corrigiendo ? 'Confirmar corrección' : 'Confirmar autorización' }}
          </Button>
          <Button v-if="corrigiendo" variant="outline" class="control-tactil" type="button" :disabled="enviando" @click="cancelarCorreccion">Cancelar corrección</Button>
        </div>
      </section>

      <AlertDialog v-model:open="dialogoAbierto">
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>{{ corrigiendo ? '¿Confirmar la corrección?' : '¿Confirmar la autorización?' }}</AlertDialogTitle>
            <AlertDialogDescription>
              Se autorizarán {{ resumenDecisiones.aAutorizar }} de {{ resumenDecisiones.pedidas }} comidas pedidas de {{ pedido.sector.nombre }} para el {{ formatearFecha(pedido.fecha_pedido.slice(0, 10)) }}.
              Las {{ resumenDecisiones.pedidas - resumenDecisiones.aAutorizar }} restantes quedarán como no autorizadas.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <ul class="dialogo__lista">
            <li v-for="fila in resumenDecisiones.porComida" :key="fila.nombre">{{ fila.nombre }}: {{ fila.aAutorizar }} de {{ fila.pedidas }}</li>
          </ul>
          <AlertDialogFooter>
            <AlertDialogCancel class="control-tactil">Volver</AlertDialogCancel>
            <AlertDialogAction class="control-tactil" @click="enviar">Confirmar</AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>

      <section v-if="pendiente" class="bloque" aria-labelledby="titulo-rechazar">
        <h2 id="titulo-rechazar">Rechazar pedido completo</h2>
        <form class="rechazo" novalidate @submit.prevent="solicitarRechazo">
          <div class="campo">
            <Label for="motivo-rechazo">Motivo del rechazo (obligatorio)</Label>
            <Textarea
              id="motivo-rechazo"
              v-model="motivo"
              :maxlength="MOTIVO_MAX"
              :disabled="enviando"
              :aria-invalid="!!errorMotivo"
              :aria-describedby="errorMotivo ? 'error-motivo' : 'ayuda-motivo'"
              @input="errorMotivo = ''"
            />
            <p v-if="errorMotivo" id="error-motivo" class="error-campo" role="alert">{{ errorMotivo }}</p>
            <p v-else id="ayuda-motivo" class="ayuda">{{ motivo.trim().length }} de {{ MOTIVO_MAX }} caracteres. El Jefe de Servicio verá este motivo.</p>
          </div>
          <Button variant="destructive" class="control-tactil" type="submit" :disabled="enviando">Rechazar pedido</Button>
        </form>
      </section>

      <AlertDialog v-model:open="dialogoRechazo">
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>¿Rechazar el pedido completo?</AlertDialogTitle>
            <AlertDialogDescription>
              Se rechazarán las {{ pedido.cantidades_pedidas.total }} comidas pedidas de {{ pedido.sector.nombre }} para el {{ formatearFecha(pedido.fecha_pedido.slice(0, 10)) }}. Esta acción no se puede deshacer.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <p class="dialogo__motivo"><strong>Motivo:</strong> {{ motivo.trim() }}</p>
          <AlertDialogFooter>
            <AlertDialogCancel class="control-tactil">Volver</AlertDialogCancel>
            <AlertDialogAction variant="destructive" class="control-tactil" @click="rechazar">Rechazar</AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>

      <section class="bloque" aria-labelledby="titulo-personas">
        <h2 id="titulo-personas">Personas y comidas</h2>
        <div class="tabla-contenedor">
          <table class="tabla">
            <caption class="visualmente-oculto">Solicitudes del pedido por persona y comida</caption>
            <thead>
              <tr>
                <th scope="col">Persona</th>
                <th v-for="comida in comidas" :key="comida.id" scope="col">
                  {{ comida.nombre }}
                  <Button
                    v-if="editando" variant="link" class="control-tactil grupo" type="button" :disabled="enviando"
                    :aria-label="`Todas las solicitudes de ${comida.nombre}: autorizar o quitar`"
                    @click="alternarGrupo((s) => s.tipo_comida.id === comida.id)"
                  >Todas</Button>
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="fila in personas" :key="fila.persona.id">
                <th scope="row" data-etiqueta="Persona">
                  {{ fila.persona.apellido }}, {{ fila.persona.nombre }}
                  <span class="dni">DNI {{ fila.persona.dni }}</span>
                  <Button
                    v-if="editando" variant="link" class="control-tactil grupo" type="button" :disabled="enviando"
                    :aria-label="`Todas sus comidas, ${fila.persona.nombre} ${fila.persona.apellido}: autorizar o quitar`"
                    @click="alternarGrupo((s) => s.persona.id === fila.persona.id)"
                  >Todas sus comidas</Button>
                </th>
                <td v-for="comida in comidas" :key="comida.id" :data-etiqueta="comida.nombre">
                  <div v-if="fila.porComida[comida.id]" class="celda">
                    <span class="menu">{{ fila.porComida[comida.id]!.tipo_menu.nombre }}</span>
                    <span v-if="fila.porComida[comida.id]!.condicion" class="condicion" :class="`condicion--${fila.porComida[comida.id]!.condicion}`">
                      {{ fila.porComida[comida.id]!.condicion === 'excepcion' ? 'Excepción' : 'Regular' }}
                    </span>
                    <label v-if="editando" class="autorizar">
                      <Checkbox
                        :model-value="decisiones[fila.porComida[comida.id]!.solicitud_id] === true"
                        :disabled="enviando"
                        @update:model-value="(valor) => (decisiones[fila.porComida[comida.id]!.solicitud_id] = valor === true)"
                      />
                      Autorizar<span class="visualmente-oculto"> {{ comida.nombre }} de {{ fila.persona.nombre }} {{ fila.persona.apellido }}</span>
                    </label>
                    <span v-else class="decision" :class="decision(fila.porComida[comida.id]!).clase">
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
.bloque--decision { border-color: var(--color-ludovica); border-width: 2px; }
.ayuda { margin: 0; color: var(--color-musgo-gris); }
.acciones { display: flex; flex-wrap: wrap; gap: 8px; }
.confirmar { justify-self: start; background: var(--color-ludovica); color: var(--color-hueso); }
.resumen-decision__tablas { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
.tabla--compacta td { text-align: right; }
.grupo { display: flex; padding-inline: 0; height: auto; }
/* La casilla mide 16 px: la etiqueta completa es el área táctil de 48 px. */
.autorizar { display: inline-flex; align-items: center; gap: 8px; min-height: 48px; padding-right: 8px; cursor: pointer; font-weight: 600; }
.dialogo__lista { margin: 0; padding-left: 20px; }
.aviso--rechazo { border: 1px solid var(--color-error); color: var(--color-tinta); }
.rechazo { display: grid; gap: 12px; }
.rechazo > button { justify-self: start; }
.campo { display: grid; gap: 8px; }
.error-campo { margin: 0; color: var(--color-error); }
.dialogo__motivo { margin: 0; overflow-wrap: anywhere; }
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
