<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { X } from '@lucide/vue'

import CargandoIndicador from '@/components/CargandoIndicador.vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
import { Button } from '@/components/ui/button'
import { useAuthStore } from '@/stores/auth'
import { listarEntregas, resumenEntregas } from '../services/entregaService'

interface Comida { id: number; nombre: string }
interface Entrega {
  id: number
  fecha: string
  comidas: Comida[]
  cantidad_solicitudes: number
  entregado_a: Array<{ id: number; nombre: string; apellido: string }>
}
interface Responsable { id: number | null; dni: string; nombre: string; apellido: string }
interface GrupoEntregas { responsable: Responsable; entregas: Entrega[] }
interface Resumen {
  totales: { autorizadas: number; entregadas: number; pendientes: number }
  discriminado: Array<{
    tipo_comida: Comida
    tipo_menu: Comida
    autorizadas: number
    entregadas: number
    pendientes: number
  }>
}

const props = defineProps<{ abierto: boolean }>()
const emit = defineEmits<{ cerrar: [] }>()
const cargando = ref(false)
const error = ref(false)
const grupos = ref<GrupoEntregas[]>([])
const resumen = ref<Resumen | null>(null)
const confirmarCierre = ref(false)
const cerrandoSesion = ref(false)
const auth = useAuthStore()
const router = useRouter()
const hoy = new Date().toLocaleDateString('sv')
const fechaVisible = hoy.split('-').reverse().join('/')

function hora(fecha: string): string {
  return new Date(fecha).toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit' })
}

async function cargar(): Promise<void> {
  cargando.value = true
  error.value = false
  try {
    const [entregas, totales] = await Promise.all([
      listarEntregas({ fecha: hoy }),
      resumenEntregas({ fecha: hoy }),
    ])
    grupos.value = entregas.data.responsables
    resumen.value = totales.data
  } catch {
    error.value = true
  } finally {
    cargando.value = false
  }
}

async function cerrarSesion(): Promise<void> {
  if (cerrandoSesion.value) return
  cerrandoSesion.value = true
  try {
    await auth.logout()
  } catch {
    // La sesion local se limpia aunque falle la revocacion remota.
  } finally {
    confirmarCierre.value = false
    emit('cerrar')
    router.push({ name: 'login' })
    cerrandoSesion.value = false
  }
}

watch(() => props.abierto, (abierto) => {
  if (abierto) void cargar()
})
</script>

<template>
  <Transition name="actividad">
  <div v-if="abierto" class="actividad__capa" role="presentation" @click.self="emit('cerrar')">
    <aside class="actividad" role="dialog" aria-modal="true" aria-labelledby="titulo-actividad">
      <header class="actividad__cabecera">
        <div>
          <p class="actividad__eyebrow">Actividad del turno</p>
          <h2 id="titulo-actividad">{{ fechaVisible }}</h2>
        </div>
        <button type="button" class="actividad__cerrar" aria-label="Cerrar actividad del turno" @click="emit('cerrar')">
          <X aria-hidden="true" />
        </button>
      </header>

      <CargandoIndicador v-if="cargando" texto="Cargando actividad…" />
      <div v-else-if="error" class="actividad__error" role="alert">
        <p>No se pudo cargar la actividad del turno.</p>
        <Button type="button" variant="outline" class="control-tactil" @click="cargar">Reintentar</Button>
      </div>

      <template v-else>
        <section v-if="resumen" aria-labelledby="titulo-totales">
          <h3 id="titulo-totales">Totales del día</h3>
          <dl class="actividad__totales">
            <div><dt>Autorizadas</dt><dd>{{ resumen.totales.autorizadas }}</dd></div>
            <div><dt>Entregadas</dt><dd>{{ resumen.totales.entregadas }}</dd></div>
            <div><dt>Pendientes</dt><dd>{{ resumen.totales.pendientes }}</dd></div>
          </dl>
          <ul v-if="resumen.discriminado.length" class="actividad__desglose">
            <li v-for="item in resumen.discriminado" :key="`${item.tipo_comida.id}-${item.tipo_menu.id}`">
              <span>{{ item.tipo_comida.nombre }} · {{ item.tipo_menu.nombre }}</span>
              <strong>{{ item.entregadas }}/{{ item.autorizadas }}</strong>
            </li>
          </ul>
        </section>

        <section aria-labelledby="titulo-entregas">
          <h3 id="titulo-entregas">Entregas realizadas</h3>
          <EstadoVacio v-if="!grupos.length" titulo="Todavía no hay entregas" descripcion="Las entregas registradas durante el turno aparecerán aquí." />
          <div v-else class="actividad__grupos">
            <article v-for="grupo in grupos" :key="`${grupo.responsable.dni}-${grupo.responsable.id}`" class="actividad__grupo">
              <h4>{{ grupo.responsable.apellido }}, {{ grupo.responsable.nombre }}</h4>
              <ul>
                <li v-for="entrega in grupo.entregas" :key="entrega.id">
                  <span>{{ hora(entrega.fecha) }} · {{ entrega.cantidad_solicitudes }} comida{{ entrega.cantidad_solicitudes === 1 ? '' : 's' }}</span>
                  <small>{{ entrega.comidas.map((comida) => comida.nombre).join(' · ') }}</small>
                </li>
              </ul>
            </article>
          </div>
        </section>
      </template>

      <footer class="actividad__pie">
        <button type="button" class="actividad__logout" @click="confirmarCierre = true">
          Cerrar sesión
        </button>
      </footer>
    </aside>

    <Transition name="confirmacion">
      <div v-if="confirmarCierre" class="confirmacion__capa" role="presentation" @click.self="confirmarCierre = false">
        <section class="confirmacion" role="dialog" aria-modal="true" aria-labelledby="titulo-confirmar-cierre">
          <h3 id="titulo-confirmar-cierre">¿Cerrar sesión?</h3>
          <p>Se cerrará la sesión del turno actual.</p>
          <div class="confirmacion__acciones">
            <Button type="button" variant="outline" class="control-tactil" :disabled="cerrandoSesion" @click="confirmarCierre = false">
              Cancelar
            </Button>
            <Button type="button" class="control-tactil" :disabled="cerrandoSesion" @click="cerrarSesion">
              {{ cerrandoSesion ? 'Cerrando…' : 'Cerrar sesión' }}
            </Button>
          </div>
        </section>
      </div>
    </Transition>
  </div>
  </Transition>
</template>

<style scoped>
.actividad__capa { position: fixed; inset: 0; z-index: 40; display: flex; justify-content: flex-end; background: rgb(0 0 0 / 45%); }
.actividad { width: min(100%, 520px); height: 100%; overflow-y: auto; display: grid; align-content: start; gap: 24px; padding: 24px; background: var(--color-hueso); color: var(--color-tinta); box-shadow: -8px 0 32px rgb(0 0 0 / 20%); }
.actividad__cabecera { display: flex; align-items: start; justify-content: space-between; gap: 16px; }
.actividad__eyebrow, .actividad h2, .actividad h3, .actividad h4 { margin: 0; }
.actividad__eyebrow { color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.actividad h2, .actividad h3, .actividad h4 { color: var(--color-bosque); }
.actividad h3 { margin-bottom: 12px; font-size: var(--text-body); }
.actividad__cerrar { display: grid; place-items: center; width: 48px; height: 48px; border: 0; border-radius: 8px; background: transparent; color: var(--color-bosque); cursor: pointer; }
.actividad__cerrar:hover, .actividad__cerrar:focus-visible { background: var(--color-rocio); }
.actividad__totales { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 0; }
.actividad__totales div { padding: 12px; border: 1px solid var(--color-plata); border-radius: 8px; }
.actividad__totales dt { color: var(--color-musgo-gris); font-size: var(--text-caption); }
.actividad__totales dd { margin: 4px 0 0; color: var(--color-bosque); font-size: var(--text-heading-sm); font-weight: 700; }
.actividad__desglose, .actividad__grupo ul { display: grid; gap: 8px; margin: 12px 0 0; padding: 0; list-style: none; }
.actividad__desglose li, .actividad__grupo li { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--color-plata); }
.actividad__grupo { padding: 14px; border: 1px solid var(--color-plata); border-radius: 10px; }
.actividad__grupo small { width: 100%; color: var(--color-musgo-gris); }
.actividad__error { display: grid; justify-items: center; gap: 12px; text-align: center; }
.actividad__error p { margin: 0; color: var(--color-error); }
.actividad__pie { margin-top: auto; padding-top: 8px; border-top: 1px solid var(--color-plata); }
.actividad__logout { width: 100%; min-height: 48px; border: 1px solid var(--color-error); border-radius: 8px; background: transparent; color: var(--color-error); font-weight: 700; cursor: pointer; }
.actividad__logout:hover, .actividad__logout:focus-visible { background: color-mix(in srgb, var(--color-error) 10%, transparent); }
.confirmacion__capa { position: fixed; inset: 0; z-index: 50; display: grid; place-items: center; padding: 20px; background: rgb(0 0 0 / 48%); }
.confirmacion { width: min(100%, 380px); display: grid; gap: 12px; padding: 24px; border: 1px solid var(--color-plata); border-radius: 12px; background: var(--color-hueso); color: var(--color-tinta); box-shadow: 0 16px 48px rgb(0 0 0 / 24%); }
.confirmacion h3, .confirmacion p { margin: 0; }
.confirmacion h3 { color: var(--color-bosque); }
.confirmacion p { color: var(--color-musgo-gris); }
.confirmacion__acciones { display: flex; justify-content: flex-end; gap: 8px; margin-top: 8px; }
.control-tactil { min-width: 48px; min-height: 48px; }
.actividad-enter-active, .actividad-leave-active { transition: opacity 220ms ease; }
.actividad-enter-active .actividad, .actividad-leave-active .actividad { transition: transform 260ms cubic-bezier(.22, 1, .36, 1); }
.actividad-enter-from, .actividad-leave-to { opacity: 0; }
.actividad-enter-from .actividad, .actividad-leave-to .actividad { transform: translateX(28px); }
.confirmacion-enter-active, .confirmacion-leave-active { transition: opacity 160ms ease; }
.confirmacion-enter-active .confirmacion, .confirmacion-leave-active .confirmacion { transition: transform 180ms ease, opacity 160ms ease; }
.confirmacion-enter-from, .confirmacion-leave-to { opacity: 0; }
.confirmacion-enter-from .confirmacion, .confirmacion-leave-to .confirmacion { transform: translateY(8px) scale(.98); opacity: 0; }
@media (prefers-reduced-motion: reduce) {
  .actividad-enter-active, .actividad-leave-active, .actividad-enter-active .actividad, .actividad-leave-active .actividad,
  .confirmacion-enter-active, .confirmacion-leave-active, .confirmacion-enter-active .confirmacion, .confirmacion-leave-active .confirmacion { transition: none; }
}
@media (max-width: 767px) { .actividad { padding: 16px; } }
</style>
