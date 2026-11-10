<script setup lang="ts">
import EstadoVacio from '@/components/EstadoVacio.vue'
</script>

<template>
  <section class="modulo" aria-labelledby="titulo-modulo">
    <h1 id="titulo-modulo">Entrega de comidas</h1>
    <EstadoVacio
      titulo="Módulo en construcción"
      descripcion="Búsqueda por DNI con teclado en pantalla, comidas autorizadas y registro de retiro."
    />
  </section>
</template>

<style scoped>
.modulo {
  display: grid;
  gap: 24px;
}

/* Fondo Pino del kiosco: el título usa el color claro del layout. */
.modulo h1 {
  color: inherit;
}

.modulo :deep(.vacio) {
  background-color: var(--color-hueso);
}
</style>
