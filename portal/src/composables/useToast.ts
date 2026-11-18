import { ref } from 'vue'

export interface ToastItem {
  id: number
  tipo: 'exito' | 'error' | 'info' | 'advertencia'
  titulo?: string
  mensaje: string
  duracion?: number
}

const toasts = ref<ToastItem[]>([])
let idSecuencia = 0

export function useToast() {
  function toast(mensaje: string, tipo: ToastItem['tipo'] = 'info', titulo?: string, duracion = 4000) {
    const id = ++idSecuencia
    const item: ToastItem = { id, tipo, titulo, mensaje, duracion }
    toasts.value.push(item)

    if (duracion > 0) {
      setTimeout(() => {
        remover(id)
      }, duracion)
    }
  }

  function exito(mensaje: string, titulo = 'Éxito') {
    toast(mensaje, 'exito', titulo)
  }

  function error(mensaje: string, titulo = 'Error') {
    toast(mensaje, 'error', titulo, 5000)
  }

  function remover(id: number) {
    toasts.value = toasts.value.filter((t) => t.id !== id)
  }

  return { toasts, toast, exito, error, remover }
}
