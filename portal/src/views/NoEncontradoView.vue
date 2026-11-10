<script setup lang="ts">
import { RouterLink } from 'vue-router'

import EstadoVacio from '@/components/EstadoVacio.vue'
</script>

<template>
  <main class="contenedor no-encontrado">
    <h1 class="visualmente-oculto">Página no encontrada</h1>
    <EstadoVacio titulo="Página no encontrada" descripcion="La dirección no existe.">
      <RouterLink to="/" class="boton boton--primario">Volver al inicio</RouterLink>
    </EstadoVacio>
  </main>
</template>

<style scoped>
.no-encontrado {
  padding-block: 64px;
}
</style>
