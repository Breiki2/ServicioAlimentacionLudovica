<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { X } from '@lucide/vue'
import { consultarEstadoApi, type EstadoApi } from '@/services/healthService'

const estado = ref<EstadoApi>('fuera_de_servicio')
const abierto = ref(false)
const consulta = ref(0)
let intervalo: ReturnType<typeof setInterval> | undefined

const etiquetas: Record<EstadoApi, string> = {
  activo: 'Activo',
  mantenimiento: 'En mantenimiento',
  fuera_de_servicio: 'Fuera de servicio',
}

async function actualizar(): Promise<void> {
  estado.value = await consultarEstadoApi()
  consulta.value += 1
}

function cerrarConEscape(evento: KeyboardEvent): void {
  if (evento.key === 'Escape') abierto.value = false
}

onMounted(() => {
  void actualizar()
  intervalo = setInterval(() => void actualizar(), 10000)
  document.addEventListener('keydown', cerrarConEscape)
})

onBeforeUnmount(() => {
  if (intervalo) clearInterval(intervalo)
  document.removeEventListener('keydown', cerrarConEscape)
})
</script>

<template>
  <div class="healthcheck">
    <button
      type="button"
      class="healthcheck__boton"
      :aria-expanded="abierto"
      aria-controls="healthcheck-detalle"
      @click="abierto = true"
    >
      <span>Estado del servidor: {{ etiquetas[estado] }}</span>
      <svg :key="consulta" class="healthcheck__punto" :class="`healthcheck__punto--${estado}`" viewBox="0 0 20 20" aria-hidden="true"><circle class="healthcheck__anillo-fondo" cx="10" cy="10" r="8" /><circle class="healthcheck__anillo" cx="10" cy="10" r="8" /><circle class="healthcheck__centro" cx="10" cy="10" r="4" /></svg>
    </button>

    <Transition name="healthcheck">
      <div v-if="abierto" class="healthcheck__capa" role="presentation" @click.self="abierto = false">
        <section id="healthcheck-detalle" class="healthcheck__modal" role="dialog" aria-modal="true" aria-labelledby="healthcheck-titulo">
          <button type="button" class="healthcheck__cerrar" aria-label="Cerrar información del estado" @click="abierto = false"><X aria-hidden="true" /></button>
          <h2 id="healthcheck-titulo">Estado del servidor</h2>
          <p><strong>Activo:</strong> El servidor del sistema (API) se encuentra activo, responde correctamente y se puede operar con normalidad.</p>
          <p><strong>En mantenimiento:</strong> El servidor del sistema se encuentra temporalmente pausado por tareas administrativas.</p>
          <p><strong>Fuera de servicio:</strong> No se pudo establecer conexión con el servidor del sistema; las operaciones no se encuentran disponibles. Por favor revise su conexión de internet o contacte a soporte.</p>
        </section>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.healthcheck__boton { display: inline-flex; align-items: center; gap: 8px; min-height: var(--kiosk-target); padding: 0 12px; border: 1px solid var(--color-piedra); border-radius: var(--radius-pills); background: var(--color-brote); color: var(--color-tinta); font-size: var(--text-caption); font-weight: 700; cursor: pointer; }
.healthcheck__boton:hover, .healthcheck__boton:focus-visible { border-color: var(--color-ludovica); background: var(--color-niebla-menta); }
.healthcheck__punto { width: 20px; height: 20px; flex: 0 0 auto; overflow: visible; }.healthcheck__anillo-fondo, .healthcheck__anillo { fill: none; stroke-width: 2; transform: rotate(-90deg); transform-origin: 50% 50%; }.healthcheck__anillo-fondo { stroke: color-mix(in srgb, currentColor 18%, transparent); }.healthcheck__anillo, .healthcheck__centro { animation: healthcheck-ciclo 10s linear both; }.healthcheck__anillo { stroke: currentColor; stroke-linecap: round; stroke-dasharray: 50.27; }.healthcheck__centro { fill: currentColor; }.healthcheck__punto--activo { color: var(--color-success); }.healthcheck__punto--mantenimiento { color: var(--color-warning); }.healthcheck__punto--fuera_de_servicio { color: var(--color-error); }
@keyframes healthcheck-ciclo {
  0% { stroke-dashoffset: 50.27; opacity: 1; }
  70% { stroke-dashoffset: 4; opacity: 1; }
  80% { stroke-dashoffset: 50.27; opacity: 0; }
  88% { stroke-dashoffset: 50.27; opacity: 1; }
  100% { stroke-dashoffset: 50.27; opacity: 1; }
}
.healthcheck__capa { position: fixed; inset: 0; z-index: 60; background: transparent; }.healthcheck__modal { position: absolute; top: 76px; right: 20px; width: min(380px, calc(100vw - 32px)); padding: 20px; border: 1px solid var(--color-plata); border-radius: 14px; background: var(--color-hueso); color: var(--color-tinta); box-shadow: 0 16px 44px rgb(0 0 0 / 22%); }.healthcheck__modal h2 { margin: 0 28px 12px 0; color: var(--color-bosque); font-size: var(--text-subheading); }.healthcheck__modal p { margin: 10px 0 0; color: var(--color-musgo-gris); font-size: var(--text-body-sm); line-height: 1.45; }.healthcheck__cerrar { position: absolute; top: 10px; right: 10px; display: grid; place-items: center; width: 40px; height: 40px; border: 0; border-radius: 8px; background: transparent; color: var(--color-bosque); cursor: pointer; }.healthcheck__cerrar:hover, .healthcheck__cerrar:focus-visible { background: var(--color-rocio); }
.healthcheck-enter-active, .healthcheck-leave-active { transition: opacity 160ms ease; }.healthcheck-enter-active .healthcheck__modal, .healthcheck-leave-active .healthcheck__modal { transition: transform 180ms ease, opacity 160ms ease; }.healthcheck-enter-from, .healthcheck-leave-to { opacity: 0; }.healthcheck-enter-from .healthcheck__modal, .healthcheck-leave-to .healthcheck__modal { transform: translateY(-8px) scale(.98); opacity: 0; }
@media (max-width: 767px) { .healthcheck__modal { right: 12px; } }
@media (prefers-reduced-motion: reduce) { .healthcheck-enter-active, .healthcheck-leave-active, .healthcheck-enter-active .healthcheck__modal, .healthcheck-leave-active .healthcheck__modal { transition: none; }.healthcheck__anillo, .healthcheck__centro { animation: none; } }
</style>
