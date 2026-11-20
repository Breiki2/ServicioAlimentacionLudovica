<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'

import ThemeToggle from '@/components/ThemeToggle.vue'
import { useConfigStore } from '@/stores/config'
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
  margin: 0;
  color: inherit;
  font-family: 'Playfair Display', Georgia, 'Times New Roman', serif;
  font-size: var(--text-display);
  font-weight: 500;
  line-height: 1.1;
  letter-spacing: -0.02em;
  text-wrap: balance;
}

.destacado-oscuro {
  font-weight: 900;
  font-style: normal;
  color: var(--color-menta);
  text-decoration: underline;
  text-decoration-color: color-mix(in srgb, var(--color-menta) 50%, transparent);
  text-decoration-thickness: 0.045em;
  text-underline-offset: 0.16em;
}

.mantenimiento__mensaje {
  max-width: 46ch;
  margin: 0;
  font-size: var(--text-subheading);
  line-height: 1.6;
  color: #c9dedb;
  text-wrap: pretty;
}

.mantenimiento > .boton {
  margin-top: 8px;
}
</style>
