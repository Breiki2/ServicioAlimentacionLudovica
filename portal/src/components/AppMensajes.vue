<script setup lang="ts">
import { useMensajesStore, type TipoMensaje } from '@/stores/mensajes'

const store = useMensajesStore()

const ETIQUETAS: Record<TipoMensaje, string> = {
  info: 'Información',
  success: 'Confirmación',
  warning: 'Advertencia',
  error: 'Error',
}
</script>

<template>
  <section class="mensajes" aria-live="polite" aria-label="Mensajes del sistema">
    <div
      v-for="mensaje in store.mensajes"
      :key="mensaje.id"
      class="mensaje"
      :class="`mensaje--${mensaje.tipo}`"
      :role="mensaje.tipo === 'error' ? 'alert' : 'status'"
    >
      <p>
        <strong>{{ ETIQUETAS[mensaje.tipo] }}:</strong>
        {{ mensaje.texto }}
      </p>
      <button
        type="button"
        class="mensaje__cerrar"
        aria-label="Cerrar mensaje"
        @click="store.quitar(mensaje.id)"
      >
        ×
      </button>
    </div>
  </section>
</template>

<style scoped>
.mensajes {
  position: fixed;
  inset: auto 16px 16px;
  z-index: 50;
  display: grid;
  gap: 8px;
  max-width: 480px;
  margin-inline: auto;
}

.mensaje {
  --tono: var(--color-info);
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 12px 12px 16px;
  border: 1px solid color-mix(in srgb, var(--tono) 40%, transparent);
  border-left: 4px solid var(--tono);
  border-radius: var(--radius-cards);
  background-color: var(--color-brote);
  box-shadow: var(--shadow-menu);
}

.mensaje p {
  flex: 1;
  margin: 0;
}

.mensaje--success {
  --tono: var(--color-success);
}

.mensaje--warning {
  --tono: var(--color-warning);
}

.mensaje--error {
  --tono: var(--color-error);
}

.mensaje__cerrar {
  min-width: var(--touch-target);
  min-height: var(--touch-target);
  margin: -8px -4px -8px 0;
  border: 0;
  background: none;
  color: var(--color-musgo-gris);
  font-size: 1.5rem;
  cursor: pointer;
}
</style>
