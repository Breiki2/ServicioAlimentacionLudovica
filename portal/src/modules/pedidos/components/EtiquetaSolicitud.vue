<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  tipo: 'menu' | 'condicion' | 'autorizacion'
  texto: string
  estado?: 'regular' | 'excepcion' | 'pendiente' | 'autorizada' | 'rechazada'
}>()

const estilo = computed(() => {
  if (props.tipo === 'menu') return { backgroundColor: 'var(--color-salvia)', color: 'var(--color-tinta)' }
  if (props.estado === 'regular') return { backgroundColor: 'color-mix(in srgb, var(--color-ludovica) 15%, var(--color-hueso))', color: 'var(--color-ludovica)' }
  if (props.estado === 'excepcion' || props.estado === 'rechazada') return { backgroundColor: 'color-mix(in srgb, var(--color-error) 14%, var(--color-hueso))', color: 'var(--color-error)' }
  if (props.estado === 'pendiente') return { backgroundColor: 'var(--color-ambar)', color: 'var(--color-pino)' }
  return { backgroundColor: 'var(--color-menta-palida)', color: 'var(--color-success)' }
})
</script>

<template>
  <span class="etiqueta" :style="estilo">{{ texto }}</span>
</template>

<style scoped>
.etiqueta {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  border-radius: var(--radius-pills);
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
}
</style>
