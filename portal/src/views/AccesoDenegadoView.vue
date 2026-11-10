<script setup lang="ts">
import { RouterLink } from 'vue-router'

import EstadoVacio from '@/components/EstadoVacio.vue'
</script>

<template>
  <section aria-labelledby="titulo-denegado">
    <h1 id="titulo-denegado" class="visualmente-oculto">Acceso denegado</h1>
    <EstadoVacio
      titulo="Acceso denegado"
      descripcion="Tu rol no tiene permiso para ver esta sección."
    >
      <RouterLink to="/" class="boton boton--primario">Ir a mi inicio</RouterLink>
    </EstadoVacio>
  </section>
</template>
