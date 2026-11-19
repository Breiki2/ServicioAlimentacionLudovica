<script setup lang="ts">
import { ref } from 'vue'

withDefaults(defineProps<{
  as?: 'div' | 'section' | 'form'
}>(), {
  as: 'section',
})

const element = ref<HTMLElement | null>(null)
defineExpose({ focus: () => element.value?.focus() })
</script>

<template>
  <component :is="as" ref="element" class="surface-panel">
    <slot />
  </component>
</template>

<style scoped>
.surface-panel {
  display: grid;
  gap: 16px;
  min-width: 0;
  padding: 20px;
  border: 1px solid var(--color-plata);
  border-radius: var(--radius-cards);
  background: var(--color-hueso);
}

@media (max-width: 767px) {
  .surface-panel { padding: 16px; }
}
</style>
