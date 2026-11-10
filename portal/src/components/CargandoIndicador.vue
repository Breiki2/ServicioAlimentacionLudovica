<script setup lang="ts">
withDefaults(defineProps<{ texto?: string }>(), { texto: 'Cargando…' })
</script>

<template>
  <div class="cargando" role="status">
    <span class="cargando__circulo" aria-hidden="true"></span>
    <span>{{ texto }}</span>
  </div>
</template>

<style scoped>
.cargando {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 24px;
  color: var(--color-musgo-gris);
}

.cargando__circulo {
  width: 20px;
  height: 20px;
  border: 3px solid var(--color-plata);
  border-top-color: var(--color-ludovica);
  border-radius: 50%;
  animation: girar 0.8s linear infinite;
}

@keyframes girar {
  to {
    transform: rotate(360deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .cargando__circulo {
    animation-duration: 2.4s;
  }
}
</style>
