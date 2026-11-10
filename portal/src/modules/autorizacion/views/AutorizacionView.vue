<script setup lang="ts">
import EstadoVacio from '@/components/EstadoVacio.vue'
</script>

<template>
  <section class="modulo" aria-labelledby="titulo-modulo">
    <h1 id="titulo-modulo">Autorización de pedidos</h1>
    <EstadoVacio titulo="Módulo en construcción" descripcion="Vistas diaria y semanal, autorización nominada y masiva, rechazos y cupos." />
  </section>
</template>

<style scoped>
.modulo {
  display: grid;
  gap: 24px;
}
</style>
