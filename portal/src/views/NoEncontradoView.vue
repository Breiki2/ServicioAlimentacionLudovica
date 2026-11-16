<script setup lang="ts">
import { RouterLink } from 'vue-router'

import EstadoVacio from '@/components/EstadoVacio.vue'
import ThemeToggle from '@/components/ThemeToggle.vue'
</script>

<template>
  <main class="contenedor no-encontrado">
    <div class="no-encontrado__controles"><ThemeToggle /></div>
    <h1 class="visualmente-oculto">Página no encontrada</h1>
    <EstadoVacio titulo="Página no encontrada" descripcion="La dirección no existe.">
      <RouterLink to="/" class="boton boton--primario">Volver al inicio</RouterLink>
    </EstadoVacio>
  </main>
</template>

<style scoped>
.no-encontrado {
  position: relative;
  padding-block: 64px;
}

.no-encontrado__controles { display: flex; justify-content: flex-end; margin-bottom: 16px; }
</style>
