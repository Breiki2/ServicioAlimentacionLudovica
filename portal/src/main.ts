import './assets/styles/base.css'
import './modules/pedidos/pedidos.css'

import { createApp, watch } from 'vue'
import { createPinia } from 'pinia'
import { START_LOCATION } from 'vue-router'

import App from './App.vue'
import router from './router'
import { configurarHttp } from './api/http'
import { useAuthStore } from './stores/auth'
import { useConfigStore } from './stores/config'
import { useMensajesStore } from './stores/mensajes'
import { useTemaStore } from './stores/tema'

const app = createApp(App)

app.use(createPinia())
app.use(router)

const auth = useAuthStore()
const config = useConfigStore()
const mensajes = useMensajesStore()
useTemaStore()

// Durante la navegación inicial no se redirige desde acá: el guard conoce la ruta
// destino y la conserva en ?redirect (currentRoute todavía es START_LOCATION).
const enNavegacionInicial = () => router.currentRoute.value === START_LOCATION

configurarHttp({
  obtenerToken: () => auth.token,
  noAutorizado: () => {
    auth.cerrarSesionLocal()
    const actual = router.currentRoute.value
    if (!enNavegacionInicial() && actual.name !== 'login') {
      if (actual.name !== 'no-encontrado') auth.rutaDestino = actual.fullPath
      router.push({ name: 'login' })
    }
  },
  mantenimiento: (mensaje) => {
    config.activarMantenimiento(mensaje)
    const actual = router.currentRoute.value
    if (!enNavegacionInicial() && actual.name !== 'mantenimiento') {
      router.push({ name: 'mantenimiento', query: { redirect: actual.fullPath } })
    }
  },
  avisar: (error) => mensajes.mostrar('error', error.mensaje),
})

// Sincroniza el cierre de sesión desde otra pestaña (evento storage).
watch(
  () => auth.token,
  (nuevo) => {
    if (nuevo) return
    const actual = router.currentRoute.value
    if (!enNavegacionInicial() && !actual.meta.publica && actual.name !== 'login') {
      router.push({ name: 'login' })
    }
  },
)

config.cargar().finally(() => app.mount('#app'))
