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
      // Hoy la API exige token para /configuration; se reintenta tras el login.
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
