<script setup lang="ts">
import { computed } from 'vue'
import { CircleCheckIcon, CircleXIcon, ClockIcon, LockIcon } from '@lucide/vue'
import Chip from './Chip.vue'
import type { ChipVariant } from './chip'

const props = defineProps<{ estado: string; soloLectura?: boolean; sinAutorizadas?: boolean }>()

const ESTADOS: Record<string, { texto: string; icono: typeof ClockIcon; variante: ChipVariant }> = {
  confirmado: { texto: 'Pendiente', icono: ClockIcon, variante: 'pendiente' },
  autorizado: { texto: 'Autorizado', icono: CircleCheckIcon, variante: 'autorizada' },
  cancelado: { texto: 'Autorización cancelada', icono: CircleXIcon, variante: 'rechazada' },
  rechazado: { texto: 'Rechazado', icono: CircleXIcon, variante: 'rechazada' },
}

const actual = computed(() => {
  const estado = props.estado.trim().toLowerCase()
  const clave = estado === 'autorizado' && props.sinAutorizadas ? 'cancelado' : estado
  return ESTADOS[clave] ?? { texto: props.estado, icono: ClockIcon, variante: 'neutral' as const }
})
</script>

<template>
  <Chip :variant="actual.variante"><component :is="actual.icono" aria-hidden="true" />{{ actual.texto }}</Chip>
  <Chip v-if="soloLectura" variant="solo-lectura"><LockIcon aria-hidden="true" />Solo lectura</Chip>
</template>
