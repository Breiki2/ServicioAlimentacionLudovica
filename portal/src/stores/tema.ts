import { computed, ref, watch } from 'vue'
import { defineStore } from 'pinia'

type PreferenciaTema = 'claro' | 'oscuro' | 'sistema'
const CLAVE_TEMA = 'ludovica-tema'

function leerPreferencia(): PreferenciaTema {
  try {
    const guardada = localStorage.getItem(CLAVE_TEMA)
    if (guardada === 'claro' || guardada === 'oscuro') return guardada
  } catch {
    // Sin almacenamiento disponible se respeta la preferencia del sistema.
  }
  return 'sistema'
}

export const useTemaStore = defineStore('tema', () => {
  const preferencia = ref<PreferenciaTema>(leerPreferencia())
  const media = typeof window === 'undefined' ? null : window.matchMedia('(prefers-color-scheme: dark)')
  const sistemaOscuro = ref(media?.matches ?? false)
  const oscuro = computed(() => preferencia.value === 'oscuro' || (preferencia.value === 'sistema' && sistemaOscuro.value))

  watch([preferencia, oscuro], ([actual, esOscuro]) => {
    const root = document.documentElement
    root.classList.toggle('dark', esOscuro)
    if (actual === 'sistema') delete root.dataset.theme
    else root.dataset.theme = esOscuro ? 'dark' : 'light'
  }, { immediate: true })

  media?.addEventListener('change', (evento) => { sistemaOscuro.value = evento.matches })
  window.addEventListener('storage', (evento) => {
    if (evento.key !== CLAVE_TEMA) return
    preferencia.value = evento.newValue === 'claro' || evento.newValue === 'oscuro'
      ? evento.newValue
      : 'sistema'
  })

  function alternar(): void {
    preferencia.value = oscuro.value ? 'claro' : 'oscuro'
    try {
      localStorage.setItem(CLAVE_TEMA, preferencia.value)
    } catch {
      // El tema sigue aplicado en esta pestaña aunque no pueda persistirse.
    }
  }

  return { oscuro, alternar }
})
