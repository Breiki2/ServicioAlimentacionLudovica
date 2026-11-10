<script setup lang="ts">
import EstadoVacio from '@/components/EstadoVacio.vue'
</script>

<template>
  <section class="modulo" aria-labelledby="titulo-modulo">
    <h1 id="titulo-modulo">Carga de pedidos</h1>
    <EstadoVacio titulo="Módulo en construcción" descripcion="Personal del sector, selección de comidas, periodicidad, cupos y consulta de pedidos." />
  </section>
</template>

<style scoped>
.modulo {
  display: grid;
  gap: 24px;
}
</style>
