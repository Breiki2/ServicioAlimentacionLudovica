<script setup lang="ts">
import { computed } from 'vue'
import Chip from './Chip.vue'
import type { ChipVariant } from './chip'

const props = defineProps<{
  tipo: 'menu' | 'condicion' | 'autorizacion'
  texto: string
  estado?: 'regular' | 'excepcion' | 'pendiente' | 'autorizada' | 'rechazada'
}>()

const variante = computed<ChipVariant>(() => {
  if (props.tipo === 'menu') return 'menu'
  if (props.estado === 'regular') return 'regular'
  if (props.estado === 'excepcion') return 'excepcion'
  if (props.estado === 'pendiente') return 'pendiente'
  if (props.estado === 'autorizada') return 'autorizada'
  if (props.estado === 'rechazada') return 'rechazada'
  return 'neutral'
})
</script>

<template>
  <Chip :variant="variante">{{ texto }}</Chip>
</template>
