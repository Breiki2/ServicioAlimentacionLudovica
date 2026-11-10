<script setup lang="ts">
defineProps<{ titulo: string; descripcion?: string }>()
</script>

<template>
  <div class="vacio">
    <span class="vacio__punto" aria-hidden="true"></span>
    <p class="vacio__titulo">{{ titulo }}</p>
    <p v-if="descripcion" class="vacio__descripcion">{{ descripcion }}</p>
    <slot />
  </div>
</template>

<style scoped>
.vacio {
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: var(--card-padding);
  border: 1px dashed var(--color-neblina);
  border-radius: var(--radius-cards);
  text-align: center;
}

.vacio__punto {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: var(--color-rocio);
}

.vacio__titulo {
  margin: 0;
  font-weight: 700;
  color: var(--color-bosque);
}

.vacio__descripcion {
  margin: 0;
  color: var(--color-musgo-gris);
}
</style>
