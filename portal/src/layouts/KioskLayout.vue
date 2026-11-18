<script setup lang="ts">
import { ref } from 'vue'
import { RouterView, useRouter } from 'vue-router'
import { LogOutIcon } from '@lucide/vue'

import {
  AlertDialog,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '@/components/ui/alert-dialog'
import { Button } from '@/components/ui/button'
import ActividadTurno from '@/modules/entrega/components/ActividadTurno.vue'
import ThemeToggle from '@/components/ThemeToggle.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const actividadAbierta = ref(false)
const confirmarCierre = ref(false)
const cerrandoSesion = ref(false)

async function cerrarSesion(): Promise<void> {
  if (cerrandoSesion.value) return
  cerrandoSesion.value = true
  try {
    await auth.logout()
  } catch {
    // La sesión local se limpia aunque falle la revocación remota.
  } finally {
    confirmarCierre.value = false
    await router.push({ name: 'login' })
    cerrandoSesion.value = false
  }
}
</script>

<template>
  <div class="kiosco bg-[var(--color-hueso)] text-[var(--color-tinta)] dark:bg-[#091312]">
    <div class="kiosco__controles">
      <ThemeToggle />
      <button
        type="button"
        class="kiosco__actividad border-[var(--color-piedra)] bg-[var(--color-brote)] text-[var(--color-tinta)] hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] focus-visible:border-[var(--color-ludovica)] focus-visible:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
        aria-label="Ver actividad del turno"
        @click="actividadAbierta = true"
      >
        Actividad
      </button>
      <button
        type="button"
        class="kiosco__logout border-[var(--color-error)]/70 bg-[var(--color-brote)] text-[var(--color-error)] hover:bg-[color-mix(in_srgb,var(--color-error)_12%,transparent)] focus-visible:bg-[color-mix(in_srgb,var(--color-error)_12%,transparent)] dark:bg-[#233f3b]"
        aria-label="Cerrar sesión"
        @click="confirmarCierre = true"
      >
        <LogOutIcon class="size-4 shrink-0" aria-hidden="true" />
        <span>Cerrar sesión</span>
      </button>
    </div>
    <main class="kiosco__contenido">
      <RouterView />
    </main>
    <ActividadTurno :abierto="actividadAbierta" @cerrar="actividadAbierta = false" />

    <AlertDialog
      :open="confirmarCierre"
      @update:open="(abierto) => { if (!abierto && !cerrandoSesion) confirmarCierre = false }"
    >
      <AlertDialogContent
        class="border border-[var(--color-plata)] bg-[var(--color-hueso)] p-6 text-[var(--color-tinta)] dark:border-[#2e4a47]"
      >
        <AlertDialogHeader>
          <AlertDialogTitle class="text-[length:var(--text-heading-sm)] font-bold text-[var(--color-bosque)]">
            ¿Cerrar sesión?
          </AlertDialogTitle>
          <AlertDialogDescription class="text-[var(--color-musgo-gris)]">
            Se cerrará la sesión del turno actual.
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter class="mx-0 mb-0 border-0 bg-transparent p-0 pt-2">
          <Button
            type="button"
            variant="outline"
            size="touch"
            class="min-w-12 touch-manipulation border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:hover:bg-[#2d504b]"
            :disabled="cerrandoSesion"
            @click="confirmarCierre = false"
          >
            Cancelar
          </Button>
          <Button
            type="button"
            variant="destructive"
            size="touch"
            class="min-w-12 touch-manipulation font-bold"
            :disabled="cerrandoSesion"
            @click="cerrarSesion"
          >
            {{ cerrandoSesion ? 'Cerrando…' : 'Cerrar sesión' }}
          </Button>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  </div>
</template>

<style scoped>
.kiosco {
  position: relative;
  min-height: 100vh;
  min-height: 100dvh;
}

.kiosco__contenido {
  min-height: inherit;
  display: flex;
  flex-direction: column;
  padding: 12px 20px;
}

.kiosco__controles {
  position: absolute;
  top: 12px;
  right: 20px;
  z-index: 20;
  display: flex;
  align-items: center;
  gap: 8px;
}

@media (max-width: 767px) {
  .kiosco__contenido {
    padding: 12px;
  }

  .kiosco__controles {
    right: 12px;
  }
}

.kiosco__actividad,
.kiosco__logout {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: var(--kiosk-target);
  padding: 0 14px;
  border-width: 1px;
  border-style: solid;
  border-radius: var(--radius-pills);
  font-weight: 600;
  cursor: pointer;
}
</style>
