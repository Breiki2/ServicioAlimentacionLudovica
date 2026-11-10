import { ref } from 'vue'
import { defineStore } from 'pinia'

export type TipoMensaje = 'info' | 'success' | 'warning' | 'error'

export interface Mensaje {
  id: number
  tipo: TipoMensaje
  texto: string
}

const DURACION_MS = 6000

/** Mecanismo común de mensajes (equivalente a los flash del admin). */
export const useMensajesStore = defineStore('mensajes', () => {
  const mensajes = ref<Mensaje[]>([])
  let siguienteId = 1

  function quitar(id: number): void {
    mensajes.value = mensajes.value.filter((m) => m.id !== id)
  }

  function mostrar(tipo: TipoMensaje, texto: string): void {
    const id = siguienteId++
    mensajes.value.push({ id, tipo, texto })
    // Los errores quedan hasta que el usuario los cierre.
    if (tipo !== 'error') setTimeout(() => quitar(id), DURACION_MS)
  }

  return { mensajes, mostrar, quitar }
})
