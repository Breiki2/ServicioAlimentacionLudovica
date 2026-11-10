<script setup lang="ts">
import EstadoVacio from '@/components/EstadoVacio.vue'
</script>

<template>
  <section class="modulo" aria-labelledby="titulo-modulo">
    <h1 id="titulo-modulo">Reportes y estadísticas</h1>
    <EstadoVacio titulo="Módulo en construcción" descripcion="Indicadores, agrupamientos, gráficos y exportación CSV." />
  </section>
</template>

<style scoped>
.modulo {
  display: grid;
  gap: 24px;
}
</style>
