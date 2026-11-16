<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'

import { useConfigStore } from '@/stores/config'
import ThemeToggle from '@/components/ThemeToggle.vue'

const config = useConfigStore()
const route = useRoute()
const router = useRouter()

// Conserva la sesión: si el mantenimiento sigue, la próxima respuesta 503 vuelve acá.
function reintentar(): void {
  config.salirDeMantenimiento()
  const destino = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
  router.push(destino)
}
</script>

<template>
  <main class="mantenimiento">
    <div class="mantenimiento__controles"><ThemeToggle /></div>
    <h1 class="mantenimiento__titulo">Sistema en <em class="destacado-oscuro">mantenimiento</em></h1>
    <p class="mantenimiento__mensaje">
      {{ config.mensajeMantenimiento || 'Estamos realizando tareas de mantenimiento.' }}
    </p>
    <button type="button" class="boton boton--menta" @click="reintentar">Reintentar</button>
  </main>
</template>

<style scoped>
.mantenimiento {
  position: relative;
  min-height: 100vh;
  min-height: 100dvh;
  display: grid;
  place-content: center;
  justify-items: center;
  gap: 20px;
  padding: 32px 16px;
  background-color: var(--color-pino);
  color: #fafcfb;
  text-align: center;
}

.mantenimiento__controles { position: fixed; top: 16px; right: 16px; }

.mantenimiento__titulo {
  color: inherit;
  font-size: var(--text-heading-lg);
}

.destacado-oscuro {
  font-style: italic;
  font-weight: 500;
  color: var(--color-menta);
}

.mantenimiento__mensaje {
  max-width: 560px;
  margin: 0;
  font-size: var(--text-subheading);
  color: #c9dedb;
}
</style>
