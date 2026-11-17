<script setup lang="ts">
import { ref } from 'vue'
import { RouterView } from 'vue-router'

import ActividadTurno from '@/modules/entrega/components/ActividadTurno.vue'
import ThemeToggle from '@/components/ThemeToggle.vue'

const actividadAbierta = ref(false)
</script>

<template>
  <div class="kiosco">
    <div class="kiosco__controles">
      <ThemeToggle />
      <button
        type="button"
        class="kiosco__actividad"
        aria-label="Ver actividad del turno"
        @click="actividadAbierta = true"
      >
        Actividad
      </button>
    </div>
    <main class="kiosco__contenido">
      <RouterView />
    </main>
    <ActividadTurno :abierto="actividadAbierta" @cerrar="actividadAbierta = false" />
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

.kiosco__controles {
  position: absolute;
  top: 12px;
  right: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.kiosco__actividad {
  min-height: var(--kiosk-target);
  padding: 0 14px;
  border: 1px solid rgb(255 255 255 / 25%);
  border-radius: var(--radius-pills);
  background: transparent;
  color: var(--color-salvia);
  cursor: pointer;
}

.kiosco__actividad:hover,
.kiosco__actividad:focus-visible {
  background: rgb(255 255 255 / 12%);
}
</style>
