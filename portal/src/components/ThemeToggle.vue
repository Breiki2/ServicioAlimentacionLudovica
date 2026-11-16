<script setup lang="ts">
import { useTemaStore } from '@/stores/tema'

const tema = useTemaStore()
</script>

<template>
  <button
    class="tema-toggle"
    type="button"
    :aria-label="tema.oscuro ? 'Cambiar a tema claro' : 'Cambiar a tema oscuro'"
    :aria-pressed="tema.oscuro"
    :title="tema.oscuro ? 'Cambiar a tema claro' : 'Cambiar a tema oscuro'"
    @click="tema.alternar"
  >
    <svg v-if="tema.oscuro" viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42" />
    </svg>
    <svg v-else viewBox="0 0 24 24" aria-hidden="true">
      <path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5 8.5 8.5 0 1 0 20.5 14.2Z" />
    </svg>
    <span class="visualmente-oculto">{{ tema.oscuro ? 'Cambiar a tema claro' : 'Cambiar a tema oscuro' }}</span>
  </button>
</template>

<style scoped>
.tema-toggle {
  display: inline-grid;
  flex: 0 0 44px;
  width: 44px;
  height: 44px;
  place-items: center;
  border: 1px solid currentColor;
  border-radius: var(--radius-buttons);
  background: transparent;
  color: inherit;
  cursor: pointer;
  transition: background-color var(--transition), transform 120ms ease;
}

.tema-toggle:hover { background: color-mix(in srgb, currentColor 12%, transparent); }
.tema-toggle:active { transform: scale(.96); }
.tema-toggle svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-linecap: round; stroke-linejoin: round; stroke-width: 1.8; }

@media (prefers-reduced-motion: reduce) {
  .tema-toggle { transition: none; }
}
</style>
