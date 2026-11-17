import { ref } from 'vue'
import { defineStore } from 'pinia'

import { obtenerConfiguracion, type Configuracion } from '@/services/configService'

export const useConfigStore = defineStore('config', () => {
  const configuracion = ref<Configuracion | null>(null)
  const mensajeMantenimiento = ref<string | null>(null)

  async function cargar(): Promise<void> {
    try {
      configuracion.value = await obtenerConfiguracion()
      if (configuracion.value.modo_mantenimiento) {
        mensajeMantenimiento.value = configuracion.value.mensaje_mantenimiento
      }
    } catch {
      // La configuración se reintenta cuando la API vuelve a estar disponible.
    }
  }

  function activarMantenimiento(mensaje: string): void {
    mensajeMantenimiento.value = mensaje
  }

  function salirDeMantenimiento(): void {
    mensajeMantenimiento.value = null
  }

  return { configuracion, mensajeMantenimiento, cargar, activarMantenimiento, salirDeMantenimiento }
})
