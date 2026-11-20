<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { LockIcon, PackageCheckIcon } from '@lucide/vue'
import type { ApiError } from '@/api/http'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import Chip from '@/components/Chip.vue'
import EstadoPedido from '@/components/EstadoPedido.vue'
import EtiquetaSolicitud from '@/components/EtiquetaSolicitud.vue'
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
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Input } from '@/components/ui/input'
import { useToast } from '@/composables/useToast'
import ModuleHeader from '@/components/ModuleHeader.vue'
import SurfacePanel from '@/components/SurfacePanel.vue'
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
  correccion_bloqueada: boolean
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
const ORDEN_COMIDAS = ['desayuno', 'almuerzo', 'merienda', 'cena'] as const

const route = useRoute()
const notificaciones = useToast()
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
const busqueda = ref('')
const compararTexto = new Intl.Collator('es', { sensitivity: 'base' }).compare

const estado = computed(() => pedido.value?.estado.nombre.trim().toLowerCase() ?? '')
// Pendientes de hoy o de fechas futuras: se autorizan o rechazan (la API lo vuelve a validar).
const pendiente = computed(() => !!pedido.value && !pedido.value.solo_lectura && estado.value === 'confirmado')
const hayComidasEnServicio = computed(() => pedido.value?.solicitudes.some((s) => s.correccion_bloqueada))
const corregible = computed(() =>
  !!pedido.value && !pedido.value.solo_lectura && estado.value === 'autorizado' &&
  !pedido.value.tiene_entregas && pedido.value.solicitudes.some((s) => !s.correccion_bloqueada),
)
/** Motivo por el que un pedido autorizado ya no admite corrección. */
const motivoSinCorreccion = computed(() => {
  if (!pedido.value || estado.value !== 'autorizado' || corregible.value) return ''
  if (pedido.value.tiene_entregas) return 'La autorización no se puede corregir porque ya hay comidas entregadas.'
  if (pedido.value.solo_lectura) return 'La autorización no se puede corregir porque el pedido es de un día anterior.'
  return hayComidasEnServicio.value ? 'Las comidas de este pedido están en su franja horaria. Volvé a cargar el pedido al terminar la franja.' : ''
})
const corrigiendo = ref(false)
const editando = computed(() => pendiente.value || (corregible.value && corrigiendo.value))
const editables = computed(() =>
  (pedido.value?.solicitudes ?? []).filter((s) => !corrigiendo.value || !s.correccion_bloqueada),
)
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
const solicitudes = computed(() => {
  const termino = busqueda.value.trim().toLocaleLowerCase('es')
  return (pedido.value?.solicitudes ?? []).filter(({ persona }) =>
    `${persona.nombre} ${persona.apellido}`.toLocaleLowerCase('es').includes(termino) ||
    `${persona.apellido} ${persona.nombre}`.toLocaleLowerCase('es').includes(termino) ||
    String(persona.dni).includes(termino),
  ).sort((a, b) => {
    const porNombre = compararTexto(a.persona.nombre, b.persona.nombre)
    const porApellido = compararTexto(a.persona.apellido, b.persona.apellido)
    const porComida = posicionComida(a.tipo_comida.nombre) - posicionComida(b.tipo_comida.nombre)
    return porNombre || porApellido || porComida || a.solicitud_id - b.solicitud_id
  })
})
const personas = computed(() => {
  const grupos = new Map<number, { persona: SolicitudDetalle['persona']; menu: Opcion; comidas: Record<number, SolicitudDetalle> }>()
  for (const solicitud of solicitudes.value) {
    const grupo = grupos.get(solicitud.persona.id) ?? { persona: solicitud.persona, menu: solicitud.tipo_menu, comidas: {} }
    grupo.comidas[solicitud.tipo_comida.id] = solicitud
    grupos.set(solicitud.persona.id, grupo)
  }
  return [...grupos.values()]
})

function posicionComida(nombre: string): number {
  const posicion = ORDEN_COMIDAS.findIndex((comida) => comida === nombre.trim().toLowerCase())
  return posicion === -1 ? ORDEN_COMIDAS.length : posicion
}

function decision(solicitud: SolicitudDetalle) {
  if (!solicitud.autorizacion) return { texto: 'Pendiente' }
  return solicitud.autorizacion.autorizada
    ? { texto: 'Autorizada' }
    : { texto: 'No autorizada' }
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
  for (const solicitud of editables.value) {
    if (filtro(solicitud)) decisiones.value[solicitud.solicitud_id] = valor
  }
}

/** Autoriza todas las del grupo, o las quita si ya estaban todas autorizadas. */
function alternarGrupo(filtro: (solicitud: SolicitudDetalle) => boolean) {
  const grupo = editables.value.filter(filtro)
  marcar(filtro, !grupo.every((s) => decisiones.value[s.solicitud_id]))
}

watch(() => resumenDecisiones.value.aAutorizar, (cantidad) => { if (cantidad > 0) errorEnvio.value = '' })

function solicitarAutorizacion() {
  errorEnvio.value = !corrigiendo.value && resumenDecisiones.value.aAutorizar === 0
    ? 'Seleccioná al menos una comida. Si no corresponde autorizar nada, usá Rechazar pedido.'
    : ''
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
    const accion = corrigiendo.value && !cantidades.total ? 'Autorización cancelada'
      : corrigiendo.value ? 'Autorización corregida' : 'Autorización registrada'
    corrigiendo.value = false
    notificaciones.exito(`${accion}: ${cantidades.total} de ${respuesta.data.pedido.cantidades_pedidas.total} comidas autorizadas.`)
  } catch (causa) {
    const api = causa as ApiError
    if (api.status === 409) {
      // El pedido cambió (otro usuario o el Jefe): se informa y se recarga la versión actual.
      notificaciones.toast(api.mensaje, 'advertencia')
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

/** Valida el motivo antes de confirmar el rechazo. */
function solicitarRechazo() {
  const texto = motivo.value.trim()
  errorMotivo.value = !texto
    ? 'Indicá el motivo del rechazo.'
    : texto.length < MOTIVO_MIN
      ? `El motivo debe tener al menos ${MOTIVO_MIN} caracteres.`
      : texto.length > MOTIVO_MAX
        ? `El motivo no puede superar ${MOTIVO_MAX} caracteres.`
        : ''
  if (!errorMotivo.value) void rechazar()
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
    dialogoRechazo.value = false
    reiniciarDecisiones()
    motivo.value = ''
    notificaciones.exito('El pedido fue rechazado.')
  } catch (causa) {
    const api = causa as ApiError
    if (api.status === 409) {
      notificaciones.toast(api.mensaje, 'advertencia')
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
      <Button variant="blue" class="control-tactil" type="button" @click="cargar">Reintentar</Button>
    </p>

    <template v-else-if="pedido">
      <ModuleHeader title-id="titulo-detalle" eyebrow="Módulo Servicio de Alimentación" :description="formatearFecha(pedido.fecha_pedido.slice(0, 10))">
        <template #title>Pedido de <em class="destacado">{{ pedido.sector.nombre }}</em></template>
        <template #actions><Button as-child variant="red" size="touch"><RouterLink :to="{ name: 'autorizacion' }">Volver al listado</RouterLink></Button></template>
      </ModuleHeader>
      <div><EstadoPedido :estado="pedido.estado.nombre" :solo-lectura="pedido.solo_lectura" :sin-autorizadas="pedido.cantidades_autorizadas.total === 0 && pedido.cantidades_autorizadas.pendientes === 0" /></div>

      <p v-if="pedido.solo_lectura" class="aviso aviso--lectura" role="note">
        <LockIcon aria-hidden="true" /> Pedido de un día anterior: solo lectura.
      </p>
      <p v-if="pedido.motivo_rechazo" class="aviso aviso--rechazo" role="note">
        <strong>Motivo del rechazo:</strong> {{ pedido.motivo_rechazo }}
      </p>
      <p v-if="pedido.tiene_entregas" class="aviso aviso--lectura" role="note">
        <PackageCheckIcon aria-hidden="true" /> Este pedido ya tiene comidas entregadas.
      </p>

      <SurfacePanel v-if="editando" class="bloque bloque--decision" aria-labelledby="titulo-autorizar">
        <h2 id="titulo-autorizar">{{ corrigiendo ? 'Corregir decisiones' : 'Autorizar solicitudes' }}</h2>
        <p class="ayuda">Marcá en la tabla qué comidas se autorizan, o usá un acceso rápido. Las que queden sin marcar se registran como no autorizadas.</p>
        <p v-if="corrigiendo && hayComidasEnServicio" class="aviso aviso--lectura" role="note">
          <LockIcon aria-hidden="true" /> Los cambios individuales y masivos quedan bloqueados para las comidas en su franja horaria.
        </p>
        <div class="acciones" role="group" aria-label="Accesos rápidos">
          <Button variant="cena" class="control-tactil" type="button" :disabled="enviando" @click="marcar((s) => s.condicion === 'regular', true)">Autorizar regulares</Button>
          <Button variant="almuerzo" class="control-tactil" type="button" :disabled="enviando" @click="marcar(() => true, true)">Autorizar pedido completo</Button>
          <Button variant="desayuno" class="control-tactil" type="button" :disabled="enviando" @click="marcar(() => true, false)">{{ corrigiendo && hayComidasEnServicio ? 'Desmarcar editables' : 'Desmarcar todo' }}</Button>
          <Button v-if="pendiente" variant="red" class="control-tactil" type="button" :disabled="enviando" @click="dialogoRechazo = true">Rechazar pedido</Button>
        </div>
        <div class="resumen-decision">
          <p class="bloque__total" aria-live="polite"><span>{{ resumenDecisiones.aAutorizar }}</span> de {{ resumenDecisiones.pedidas }} comidas pedidas quedarían autorizadas</p>
          <details class="desglose"><summary>Ver detalle por comida y menú</summary><div class="resumen-decision__tablas">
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
          </details>
        </div>
        <p v-if="errorEnvio" id="error-envio" class="aviso aviso--error" role="alert">{{ errorEnvio }}</p>
        <div class="acciones">
          <Button variant="create" class="control-tactil confirmar" type="button" :disabled="enviando" :aria-describedby="errorEnvio ? 'error-envio' : undefined" @click="solicitarAutorizacion">
            {{ enviando ? 'Registrando…' : corrigiendo ? (resumenDecisiones.aAutorizar ? 'Confirmar corrección' : 'Cancelar autorización') : 'Confirmar autorización' }}
          </Button>
          <Button v-if="corrigiendo" variant="outline" class="control-tactil" type="button" :disabled="enviando" @click="cancelarCorreccion">Cancelar corrección</Button>
        </div>
      </SurfacePanel>

      <p v-if="motivoSinCorreccion" class="aviso aviso--lectura" role="note">
        <LockIcon aria-hidden="true" /> {{ motivoSinCorreccion }}
      </p>
      <SurfacePanel v-if="corregible && !corrigiendo" class="bloque" aria-labelledby="titulo-corregir">
        <h2 id="titulo-corregir">Corregir autorización</h2>
        <p class="ayuda">Podés corregir o cancelar las autorizaciones de comidas que no estén en su franja horaria. Cada cambio queda registrado con tu usuario, fecha y hora.</p>
        <Button variant="outline" class="control-tactil" type="button" @click="corrigiendo = true">Corregir autorización</Button>
      </SurfacePanel>


      <AlertDialog v-model:open="dialogoAbierto">
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>{{ corrigiendo ? (resumenDecisiones.aAutorizar ? '¿Confirmar la corrección?' : '¿Cancelar la autorización?') : '¿Confirmar la autorización?' }}</AlertDialogTitle>
            <AlertDialogDescription>
              Para el {{ formatearFecha(pedido.fecha_pedido) }}, quedarán autorizadas {{ resumenDecisiones.aAutorizar }} de las {{ resumenDecisiones.pedidas }} comidas pedidas por {{ pedido.sector.nombre }}.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <ul class="dialogo__lista">
            <li v-for="fila in resumenDecisiones.porComida" :key="fila.nombre">{{ fila.nombre }}: {{ fila.aAutorizar }} de {{ fila.pedidas }}</li>
          </ul>
          <AlertDialogFooter>
            <AlertDialogCancel class="control-tactil">Volver</AlertDialogCancel>
            <AlertDialogAction variant="blue" size="touch" class="control-tactil" @click="enviar">Confirmar</AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>

      <AlertDialog v-model:open="dialogoRechazo">
        <AlertDialogContent class="max-h-[90dvh] w-[calc(100%-2rem)] overflow-y-auto p-6 data-[size=default]:max-w-2xl data-[size=default]:sm:max-w-2xl">
          <AlertDialogHeader>
            <AlertDialogTitle>¿Rechazar el pedido completo?</AlertDialogTitle>
            <AlertDialogDescription>
              Se rechazarán las {{ pedido.cantidades_pedidas.total }} comidas pedidas de {{ pedido.sector.nombre }} para el {{ formatearFecha(pedido.fecha_pedido.slice(0, 10)) }}. Esta acción no se puede deshacer.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <div class="campo">
            <Label for="motivo-rechazo">Motivo del rechazo (obligatorio)</Label>
            <Textarea id="motivo-rechazo" v-model="motivo" class="min-h-32" :maxlength="MOTIVO_MAX" :disabled="enviando" :aria-invalid="!!errorMotivo" :aria-describedby="errorMotivo ? 'error-motivo' : 'ayuda-motivo'" @input="errorMotivo = ''" />
            <p v-if="errorMotivo" id="error-motivo" class="error-campo" role="alert">{{ errorMotivo }}</p>
            <p v-else id="ayuda-motivo" class="ayuda">{{ motivo.trim().length }} de {{ MOTIVO_MAX }} caracteres. El Jefe de Servicio verá este motivo.</p>
          </div>
          <AlertDialogFooter>
            <AlertDialogCancel class="control-tactil" :disabled="enviando">Volver</AlertDialogCancel>
            <Button variant="red" class="control-tactil" type="button" :disabled="enviando" @click="solicitarRechazo">{{ enviando ? 'Rechazando…' : 'Confirmar rechazo' }}</Button>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>

      <SurfacePanel class="bloque" aria-labelledby="titulo-personas">
        <h2 id="titulo-personas">Personas y comidas</h2>
        <div class="herramientas-personas">
          <div class="campo busqueda-personas" role="search">
            <Label for="buscar-personas">Buscar personal</Label>
            <div class="busqueda-controles">
              <Input id="buscar-personas" v-model="busqueda" class="busqueda-input" type="search" placeholder="Nombre, apellido o DNI" autocomplete="off" />
              <Button variant="blue" size="touch" type="button" :disabled="!busqueda" @click="busqueda = ''">Limpiar</Button>
            </div>
          </div>
          <div v-if="editando" class="acciones acciones-comidas" role="group" aria-label="Selección por comida">
            <Button v-for="comida in comidas" :key="comida.id" :variant="ORDEN_COMIDAS.find((nombre) => nombre === comida.nombre.trim().toLocaleLowerCase('es')) ?? 'blue'" size="touch" type="button" :disabled="enviando || !editables.some((s) => s.tipo_comida.id === comida.id)" :aria-label="`Todas las solicitudes de ${comida.nombre}: autorizar o quitar`" @click="alternarGrupo((s) => s.tipo_comida.id === comida.id)">Todas: {{ comida.nombre }}</Button>
          </div>
        </div>
        <EstadoVacio v-if="!solicitudes.length" :titulo="busqueda.trim() ? 'Sin coincidencias' : 'No hay solicitudes en este pedido'" />
        <div v-else class="tabla-contenedor">
          <table class="tabla tabla-personas">
            <caption class="visualmente-oculto">Solicitudes del pedido por persona y comida</caption>
            <thead><tr><th scope="col">Persona</th><th scope="col">Tipo de menú</th><th v-for="comida in comidas" :key="comida.id" scope="col">{{ comida.nombre }}</th><th scope="col">Acción</th></tr></thead>
            <tbody>
              <tr v-for="fila in personas" :key="fila.persona.id">
                <th scope="row">
                  {{ fila.persona.nombre }} {{ fila.persona.apellido }}
                  <span class="dni">DNI {{ fila.persona.dni }}</span>
                </th>
                <td data-etiqueta="Tipo de menú"><EtiquetaSolicitud tipo="menu" :texto="fila.menu.nombre" /></td>
                <td v-for="comida in comidas" :key="comida.id" :data-etiqueta="comida.nombre">
                  <template v-if="fila.comidas[comida.id]">
                    <div v-for="solicitud in [fila.comidas[comida.id]!]" :key="solicitud.solicitud_id" class="celda comida-celda">
                      <label v-if="editando" class="autorizar">
                        <input v-model="decisiones[solicitud.solicitud_id]" class="checkbox-comida" type="checkbox" :disabled="enviando || solicitud.correccion_bloqueada" :aria-label="`Autorizar ${comida.nombre} de ${fila.persona.nombre} ${fila.persona.apellido}`" />
                      </label>
                      <EtiquetaSolicitud v-if="solicitud.condicion" tipo="condicion" :texto="solicitud.condicion === 'excepcion' ? 'Excepción' : 'Regular'" :estado="solicitud.condicion" />
                      <EtiquetaSolicitud v-if="!editando" tipo="autorizacion" :texto="decision(solicitud).texto" :estado="solicitud.autorizacion ? (solicitud.autorizacion.autorizada ? 'autorizada' : 'rechazada') : 'pendiente'" />
                      <Chip v-if="solicitud.entregada" variant="entregada">Entregada</Chip>
                      <span v-if="solicitud.correccion_bloqueada"><LockIcon class="mr-1 inline size-4" aria-hidden="true" /> En servicio</span>
                    </div>
                  </template>
                  <span v-else>—</span>
                </td>
                <td data-etiqueta="Acción">
                  <Button v-if="editando && editables.some((s) => s.persona.id === fila.persona.id)" variant="blue" size="touch" type="button" :disabled="enviando" :aria-label="`Todas las comidas de ${fila.persona.nombre} ${fila.persona.apellido}: autorizar o quitar`" @click="alternarGrupo((s) => s.persona.id === fila.persona.id)">Todas</Button>
                  <span v-else>—</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </SurfacePanel>
    </template>
  </section>
</template>

<style scoped>
.desglose { min-width: 0; }
.desglose > summary { padding: 12px 0; color: var(--color-ludovica); font-weight: 700; cursor: pointer; }
.desglose[open] > summary { margin-bottom: 12px; border-bottom: 1px solid var(--color-plata); }
.desglose h3 { margin: 12px 0 8px; }
.surface-panel { background: var(--color-input); }
.detalle { display: grid; gap: 24px; }
.control-tactil { min-height: 48px; min-width: 48px; }
.aviso { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0; padding: 12px 16px; border-radius: var(--radius-cards); }
.aviso svg { width: 18px; height: 18px; }
.aviso--lectura { background: var(--color-rocio); color: var(--color-bosque); }
.aviso--error { color: var(--color-error); }

.cantidades { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.bloque { align-content: start; }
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
.tabla-personas { min-width: 850px; table-layout: fixed; }
.tabla-personas th, .tabla-personas td { text-align: center; }
.tabla-personas .celda { justify-content: center; }
.tabla-personas .grupo { justify-content: center; margin-inline: auto; }
.comida-movil { display: none; }
.dni { display: block; font-weight: 400; font-size: var(--text-body-sm); color: var(--color-musgo-gris); }
.celda { display: flex; flex-wrap: wrap; gap: 4px; }
.comida-celda { align-items: center; flex-direction: column; }
.bloque--decision { border-color: var(--color-ludovica); border-width: 2px; }
.ayuda { margin: 0; color: var(--color-musgo-gris); }
.acciones { display: flex; flex-wrap: wrap; gap: 8px; }
.herramientas-personas { display: flex; flex-wrap: wrap; align-items: end; justify-content: space-between; gap: 16px; }
.busqueda-personas { flex: 1 1 260px; max-width: 420px; min-width: 0; }
.busqueda-controles { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 8px; }
.busqueda-input { width: 100%; min-height: 48px; background: var(--color-input); }
.acciones-comidas { justify-content: flex-end; }
.confirmar { justify-self: start; }
.resumen-decision__tablas { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
.tabla--compacta td { text-align: right; }
.grupo { display: flex; padding-inline: 0; height: auto; }
/* La casilla mide 16 px: la etiqueta completa es el área táctil de 48 px. */
.checkbox-comida { width: 18px; height: 18px; cursor: pointer; accent-color: var(--color-ludovica); }
.autorizar { display: inline-flex; align-items: center; gap: 8px; min-height: 48px; padding-right: 8px; cursor: pointer; font-weight: 600; }
.dialogo__lista { margin: 0; padding-left: 20px; }
.aviso--rechazo { border: 1px solid var(--color-error); color: var(--color-tinta); }
.rechazo { display: grid; gap: 12px; }
.rechazo > button { justify-self: start; }
.campo { display: grid; gap: 8px; }
.error-campo { margin: 0; color: var(--color-error); }
.dialogo__motivo { margin: 0; overflow-wrap: anywhere; }

@media (max-width: 767px) {
  .busqueda-personas { max-width: none; flex-basis: 100%; }
  .acciones-comidas { justify-content: flex-start; }
  .cantidades { grid-template-columns: 1fr; }
  /* La tabla pasa a tarjetas por persona: cada comida muestra su encabezado. */
  .tabla thead { display: none; }
  .tabla tr { display: grid; gap: 6px; margin-bottom: 12px; padding: 12px; border: 1px solid var(--color-plata); border-radius: 10px; }
  .tabla tbody th, .tabla td { display: flex; gap: 8px; padding: 0; border: none; }
  .tabla td::before { content: attr(data-etiqueta) ':'; min-width: 88px; color: var(--color-musgo-gris); }
  .tabla tbody th { flex-direction: column; }
  .tabla-personas { min-width: 0; }
  .tabla-personas tr { background: var(--color-brote); border-radius: var(--radius-cards); padding: 16px 20px; }
  .tabla-personas .comida-celda { flex-direction: row; }
  .tabla-personas tbody th, .tabla-personas td { align-items: center; text-align: left; }
  .tabla-personas td::before { content: attr(data-etiqueta) ":"; }
  .tabla-personas .comida-movil { display: inline-flex; flex: 0 0 auto; }
  .tabla-personas .celda { justify-content: flex-start; }
  .tabla-personas .grupo { margin-inline: 0; }
}
</style>
