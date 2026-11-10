<script setup lang="ts">
import { RouterView, useRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

// shortcut: el acceso discreto solo ofrece salir; sumar entregas del turno y
// totales del día al implementar el módulo de Entrega.
async function cerrarSesion(): Promise<void> {
  try {
    await auth.logout()
  } catch {
    // El interceptor HTTP ya avisó el error; la sesión local quedó limpia.
  } finally {
    router.push({ name: 'login' })
  }
}
</script>

<template>
  <div class="kiosco">
    <button type="button" class="kiosco__salir" aria-label="Cerrar sesión" @click="cerrarSesion">
      ⏻
    </button>
    <main class="kiosco__contenido">
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.kiosco {
  position: relative;
  min-height: 100vh;
  min-height: 100dvh;
  background-color: var(--color-pino);
  color: #fafcfb;
}

.kiosco__contenido {
  min-height: inherit;
  display: flex;
  flex-direction: column;
  padding: 24px 16px;
}

.kiosco__salir {
  position: absolute;
  top: 12px;
  right: 12px;
  width: var(--kiosk-target);
  height: var(--kiosk-target);
  border: 1px solid rgb(255 255 255 / 25%);
  border-radius: 50%;
  background: transparent;
  color: var(--color-salvia);
  font-size: 1.25rem;
  cursor: pointer;
}
</style>
