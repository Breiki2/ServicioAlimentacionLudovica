<script setup lang="ts">
import { computed } from 'vue'
import { CircleCheckIcon, CircleXIcon, ClockIcon, LockIcon } from '@lucide/vue'

// Color, ícono y texto juntos: el estado se distingue aunque no se perciban los colores.
const props = defineProps<{ estado: string; soloLectura?: boolean; sinAutorizadas?: boolean }>()

const ESTADOS: Record<string, { texto: string; icono: typeof ClockIcon; clase: string }> = {
  confirmado: { texto: 'Pendiente', icono: ClockIcon, clase: 'estado--pendiente' },
  autorizado: { texto: 'Autorizado', icono: CircleCheckIcon, clase: 'estado--autorizado' },
  cancelado: { texto: 'Autorización cancelada', icono: CircleXIcon, clase: 'estado--rechazado' },
  rechazado: { texto: 'Rechazado', icono: CircleXIcon, clase: 'estado--rechazado' },
}

const actual = computed(() => {
  const estado = props.estado.trim().toLowerCase()
  const clave = estado === 'autorizado' && props.sinAutorizadas ? 'cancelado' : estado
  return ESTADOS[clave] ?? { texto: props.estado, icono: ClockIcon, clase: '' }
})
</script>

<template>
  <span class="estado" :class="actual.clase">
    <component :is="actual.icono" aria-hidden="true" />{{ actual.texto }}
  </span>
  <span v-if="soloLectura" class="estado estado--lectura">
    <LockIcon aria-hidden="true" />Solo lectura
  </span>
</template>

<style scoped>
.estado { display: inline-flex; align-items: center; gap: 6px; margin: 2px 8px 2px 0; padding: 4px 10px; border-radius: var(--radius-pills); font-size: var(--text-body-sm); font-weight: 600; }
.estado svg { width: 16px; height: 16px; }
.estado--pendiente { background: var(--color-ambar); color: #a65300; }
.estado--autorizado { background: var(--color-menta-palida); color: var(--color-success); }
.estado--rechazado { background: color-mix(in srgb, var(--color-error) 14%, var(--color-hueso)); color: var(--color-error); }
.estado--lectura { border: 1px solid var(--color-piedra); color: var(--color-musgo-gris); }
</style>
