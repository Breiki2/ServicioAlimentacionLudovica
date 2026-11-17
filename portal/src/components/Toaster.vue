<script setup lang="ts">
import { useToast } from '@/composables/useToast'
import { CheckCircleIcon, AlertCircleIcon, InfoIcon, XIcon } from '@lucide/vue'

const { toasts, remover } = useToast()
</script>

<template>
  <div class="toast-container" aria-live="polite">
    <TransitionGroup name="toast">
      <div
        v-for="t in toasts"
        :key="t.id"
        class="toast"
        :class="`toast--${t.tipo}`"
        role="alert"
      >
        <div class="toast__icono">
          <CheckCircleIcon v-if="t.tipo === 'exito'" class="icono-svg" />
          <AlertCircleIcon v-else-if="t.tipo === 'error'" class="icono-svg" />
          <InfoIcon v-else class="icono-svg" />
        </div>
        <div class="toast__contenido">
          <strong v-if="t.titulo" class="toast__titulo">{{ t.titulo }}</strong>
          <span class="toast__mensaje">{{ t.mensaje }}</span>
        </div>
        <button type="button" class="toast__cerrar" aria-label="Cerrar notificación" @click="remover(t.id)">
          <XIcon class="icono-cerrar" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.toast-container {
  position: fixed;
  top: 24px;
  right: 24px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  z-index: 9999;
  pointer-events: none;
  max-width: 400px;
  width: calc(100vw - 48px);
}
.toast {
  pointer-events: auto;
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 16px;
  border-radius: var(--radius-cards);
  background: var(--color-hueso);
  color: var(--color-tinta);
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.15), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
  border: 1px solid var(--color-plata);
  font-size: var(--text-body-sm);
}
.toast--exito {
  border-color: color-mix(in srgb, var(--color-success) 45%, var(--color-plata));
}
.toast--exito .toast__icono {
  color: var(--color-success);
}
.toast--error {
  border-color: color-mix(in srgb, var(--color-error) 45%, var(--color-plata));
}
.toast--error .toast__icono {
  color: var(--color-error);
}
.toast--info {
  border-color: color-mix(in srgb, var(--color-info) 45%, var(--color-plata));
}
.toast--info .toast__icono {
  color: var(--color-info);
}

.toast__icono {
  display: flex;
  align-items: center;
  flex-shrink: 0;
  margin-top: 1px;
}
.icono-svg {
  width: 18px;
  height: 18px;
}
.toast__contenido {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
}
.toast__titulo {
  font-weight: 700;
  color: var(--color-tinta);
}
.toast__mensaje {
  color: var(--color-tinta);
  line-height: 1.4;
}
.toast__cerrar {
  background: none;
  border: none;
  padding: 2px;
  cursor: pointer;
  color: var(--color-musgo-gris);
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.toast__cerrar:hover {
  color: var(--color-tinta);
  background: var(--color-brote);
}
.icono-cerrar {
  width: 14px;
  height: 14px;
}

.toast-enter-active,
.toast-leave-active {
  transition: all 0.25s ease-out;
}
.toast-enter-from {
  opacity: 0;
  transform: translateY(-10px) scale(0.98);
}
.toast-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
</style>
