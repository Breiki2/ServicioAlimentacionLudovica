<script setup lang="ts">
import type { ChipVariant } from './chip'

withDefaults(defineProps<{ variant?: ChipVariant }>(), { variant: 'neutral' })
</script>

<template>
  <span class="chip" :class="`chip--${variant}`"><slot /></span>
</template>

<style scoped>
.chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: var(--radius-pills);
  background: var(--color-rocio);
  color: var(--color-bosque);
  font-size: var(--text-caption);
  font-weight: 800;
  line-height: 1.35;
  white-space: nowrap;
}
.chip :deep(svg) { width: 1em; height: 1em; flex: 0 0 auto; }
.chip--menu { background: color-mix(in srgb, var(--color-salvia) 50%, var(--color-hueso)); color: var(--color-tinta); }
.chip--regular { background: color-mix(in srgb, var(--color-ludovica) 15%, var(--color-hueso)); color: var(--color-ludovica); }
.chip--excepcion { background: color-mix(in srgb, var(--color-warning) 18%, var(--color-hueso)); color: var(--color-warning); }
.chip--pendiente { background: var(--color-ambar); color: #644a20; }
.chip--autorizada { background: #0f67265f; color: #0d4d15; }
.chip--rechazada { background: #e2171781; color: #490b0bc1; }
.chip--excluida { background: color-mix(in srgb, var(--color-error) 14%, var(--color-hueso)); color: var(--color-error); }
.chip--solo-lectura, .chip--entregada { border: 1px solid var(--color-piedra); background: transparent; color: var(--color-musgo-gris); }
.chip--periodica, .chip--sector { background: var(--color-rocio); color: var(--color-bosque); }
.chip--personal-fijo { background: #b2d9d1; color: #123e38; }
.chip--residente { background: #dfc9ea; color: #4c285e; }
.chip--desayuno { background: #f4ddab; color: #49391d; }
.chip--almuerzo { background: #b9ddd0; color: #183d32; }
.chip--merienda { background: #e6c9d9; color: #4b293b; }
.chip--cena { background: #c9d4e8; color: #283954; }

:global(:root[data-theme='dark']) .chip--personal-fijo,
:global(.dark) .chip--personal-fijo { background: #28554e; color: #d0f0e8; }
:global(:root[data-theme='dark']) .chip--residente,
:global(.dark) .chip--residente { background: #573d64; color: #f1def9; }
:global(:root[data-theme='dark']) .chip--desayuno,
:global(.dark) .chip--desayuno { background: #765a31; color: #fff7e5; }
:global(:root[data-theme='dark']) .chip--almuerzo,
:global(.dark) .chip--almuerzo { background: #376d58; color: #eefbf4; }
:global(:root[data-theme='dark']) .chip--merienda,
:global(.dark) .chip--merienda { background: #784d64; color: #fff1f7; }
:global(:root[data-theme='dark']) .chip--cena,
:global(.dark) .chip--cena { background: #4c6283; color: #f1f5ff; }
@media (prefers-color-scheme: dark) {
  :global(:root:not([data-theme])) .chip--personal-fijo { background: #28554e; color: #d0f0e8; }
  :global(:root:not([data-theme])) .chip--residente { background: #573d64; color: #f1def9; }
  :global(:root:not([data-theme])) .chip--desayuno { background: #765a31; color: #fff7e5; }
  :global(:root:not([data-theme])) .chip--almuerzo { background: #376d58; color: #eefbf4; }
  :global(:root:not([data-theme])) .chip--merienda { background: #784d64; color: #fff1f7; }
  :global(:root:not([data-theme])) .chip--cena { background: #4c6283; color: #f1f5ff; }
}
</style>
