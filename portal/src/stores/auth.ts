import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import * as authService from '@/services/authService'
import type { Usuario } from '@/services/authService'

// localStorage: comparte sesión entre pestañas y sobrevive a cierres breves.
// shortcut: temporal hasta migrar a cookie HttpOnly; riesgo de lectura por JS ante XSS.
const CLAVE_TOKEN = 'ludovica.token'

function leerToken(): string | null {
  try {
    return localStorage.getItem(CLAVE_TOKEN)
  } catch {
    return null
  }
}

function guardarToken(token: string | null): void {
  try {
    if (token) localStorage.setItem(CLAVE_TOKEN, token)
    else localStorage.removeItem(CLAVE_TOKEN)
  } catch {
    // Sin almacenamiento disponible: el token vive solo en memoria.
  }
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(leerToken())
  const usuario = ref<Usuario | null>(null)
  const rutaDestino = ref<string | null>(null)

  const autenticado = computed(() => token.value !== null)

  if (typeof window !== 'undefined') {
    window.addEventListener('storage', (evento) => {
      if (evento.key !== CLAVE_TOKEN && evento.key !== null) return
      if (evento.newValue === token.value) return
      token.value = evento.newValue
      usuario.value = null
    })
  }

  async function login(email: string, password: string): Promise<Usuario> {
    const respuesta = await authService.login(email, password)
    return establecerSesion(respuesta.token)
  }

  async function loginConGoogle(credential: string): Promise<Usuario> {
    const respuesta = await authService.loginConGoogle(credential)
    return establecerSesion(respuesta.token)
  }

  async function establecerSesion(nuevoToken: string): Promise<Usuario> {
    token.value = nuevoToken
    guardarToken(nuevoToken)
    try {
      usuario.value = await authService.obtenerUsuarioActual()
      return usuario.value
    } catch (error) {
      cerrarSesionLocal()
      throw error
    }
  }

  async function cargarUsuario(): Promise<Usuario | null> {
    if (!token.value) return null
    usuario.value ??= await authService.obtenerUsuarioActual()
    return usuario.value
  }

  /** Devuelve y limpia la ruta destino guardada tras redirigir al login. */
  function consumirRutaDestino(): string | null {
    const destino = rutaDestino.value
    rutaDestino.value = null
    return destino
  }

  /** Limpia la sesión local sin llamar a la API (p. ej. ante un 401). */
  function cerrarSesionLocal(): void {
    token.value = null
    usuario.value = null
    guardarToken(null)
  }

  async function logout(): Promise<void> {
    try {
      if (token.value) await authService.logout()
    } finally {
      rutaDestino.value = null
      cerrarSesionLocal()
    }
  }

  return {
    token,
    usuario,
    rutaDestino,
    autenticado,
    login,
    loginConGoogle,
    cargarUsuario,
    consumirRutaDestino,
    cerrarSesionLocal,
    logout,
  }
})
