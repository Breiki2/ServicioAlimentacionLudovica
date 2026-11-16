<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import type { ApiError } from '@/api/http'
import logo from '@/assets/img/logo-ludovica.webp'
import ThemeToggle from '@/components/ThemeToggle.vue'
import { RUTA_INICIAL } from '@/constants/roles'
import { useAuthStore } from '@/stores/auth'

const mostrarPassword = ref(false)
const email = ref('')
const password = ref('')
const ingresando = ref(false)
const mensajeError = ref('')
const errores = ref<Record<string, string>>({})
const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const ROLES = ['Jefes de Servicio', 'Servicio de Alimentación', 'Sector Comedor']

async function ingresar() {
  if (ingresando.value) return
  ingresando.value = true
  mensajeError.value = ''
  errores.value = {}

  try {
    const usuario = await auth.login(email.value.trim(), password.value)
    const destino = route.query.redirect
    const ruta = typeof destino === 'string' && destino.startsWith('/') && !destino.startsWith('//')
      ? destino
      : RUTA_INICIAL[usuario.rol]
    await router.replace(ruta)
  } catch (error) {
    const api = error as ApiError
    if (api.status === 400) {
      for (const [campo, detalle] of Object.entries(api.errores ?? {})) {
        errores.value[campo] = String(detalle)
      }
      if (!Object.keys(errores.value).length) mensajeError.value = api.mensaje
    } else if (api.status === 401) {
      mensajeError.value = api.mensaje
    }
    // 403 y errores de red/servidor ya se anuncian por el mecanismo común.
  } finally {
    ingresando.value = false
  }
}
</script>

<template>
  <div class="login">
    <header class="marca">
      <span class="marca__logo">
        <img :src="logo" alt="" width="48" height="48" />
      </span>
      <span class="marca__institucion">Hospital de Niños Sor María Ludovica</span>
      <ThemeToggle />
    </header>

    <div class="escena" aria-hidden="true"></div>

    <main class="login__columna">
      <section class="acceso" aria-labelledby="titulo-ingreso">
        <p class="acceso__etiqueta">Portal del Servicio de Alimentación</p>
        <h1 id="titulo-ingreso" class="acceso__titulo">Iniciar sesión</h1>
        <p class="acceso__descripcion">
          Ingresá con tu correo institucional y contraseña.
        </p>

        <form class="formulario" @submit.prevent="ingresar">
          <div class="campo">
            <label for="email">Correo electrónico</label>
            <input
              id="email"
              v-model="email"
              type="email"
              name="email"
              autocomplete="username"
              inputmode="email"
              spellcheck="false"
              placeholder="nombre.apellido@hospital.gob.ar"
              :disabled="ingresando"
              :aria-invalid="!!errores.email"
              :aria-describedby="errores.email ? 'error-email' : undefined"
              required
            />
            <p v-if="errores.email" id="error-email" class="error-campo" role="alert">{{ errores.email }}</p>
          </div>

          <div class="campo">
            <label for="password">Contraseña</label>
            <div class="campo__password">
              <input
                id="password"
                v-model="password"
                :type="mostrarPassword ? 'text' : 'password'"
                name="password"
                autocomplete="current-password"
                :disabled="ingresando"
                :aria-invalid="!!errores.password"
                :aria-describedby="errores.password ? 'error-password' : undefined"
                required
              />
              <button
                type="button"
                class="campo__ver"
                aria-controls="password"
                :disabled="ingresando"
                @click="mostrarPassword = !mostrarPassword"
              >
                {{ mostrarPassword ? 'Ocultar' : 'Mostrar'
                }}<span class="visualmente-oculto"> contraseña</span>
              </button>
            </div>
            <p v-if="errores.password" id="error-password" class="error-campo" role="alert">{{ errores.password }}</p>
          </div>

          <p v-if="mensajeError" class="error-general" role="alert">{{ mensajeError }}</p>

          <button type="submit" class="accion accion--primaria" :disabled="ingresando" :aria-busy="ingresando">
            {{ ingresando ? 'Ingresando…' : 'Ingresar' }}
            <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">
              <path
                d="M5 12h13m-5-6 6 6-6 6"
                fill="none"
                stroke="currentColor"
                stroke-width="2.2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </button>
        </form>

        <p class="separador"><span>o continuá con</span></p>

        <button type="button" class="accion accion--google">
          <svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true">
            <path fill="#ffc107" d="M43.6 20.1H42V20H24v8h11.3A12 12 0 1 1 24 12c3 0 5.8 1.1 7.9 3l5.7-5.7A20 20 0 1 0 44 24c0-1.3-.1-2.7-.4-3.9Z" />
            <path fill="#ff3d00" d="m6.3 14.7 6.6 4.8A12 12 0 0 1 24 12c3 0 5.8 1.1 7.9 3l5.7-5.7A20 20 0 0 0 6.3 14.7Z" />
            <path fill="#4caf50" d="M24 44a20 20 0 0 0 13.4-5.2l-6.2-5.2A12 12 0 0 1 12.7 28l-6.5 5A20 20 0 0 0 24 44Z" />
            <path fill="#1976d2" d="M43.6 20.1H42V20H24v8h11.3a12 12 0 0 1-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.7-.4-3.9Z" />
          </svg>
          Iniciar sesión con Google
        </button>

      </section>

      <footer class="pie">
        <p class="pie__titulo">Acceso para</p>
        <ul class="pie__roles">
          <li v-for="rol in ROLES" :key="rol">{{ rol }}</li>
        </ul>
        <p class="pie__ayuda">¿No tenés cuenta? Solicitá el alta al Administrador del sistema.</p>
      </footer>
    </main>
  </div>
</template>

<style scoped>
.login {
  min-height: 100vh;
  min-height: 100dvh;
  display: grid;
  grid-template-areas:
    'marca'
    'acceso';
  grid-template-rows: auto 1fr;
  background-color: var(--color-hueso);
}

/* ---------- Marca: esquina superior izquierda ---------- */
.marca {
  grid-area: marca;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
}

.marca__logo {
  flex: none;
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  padding: 5px;
  border: 1px solid var(--color-plata);
  border-radius: 12px;
  background-color: #ffffff;
}

.marca__logo img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.marca__institucion {
  min-width: 0;
  font-size: 1rem;
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: -0.01em;
  color: var(--color-bosque);
}

/* ---------- Columna del formulario ---------- */
.login__columna {
  grid-area: acceso;
  display: flex;
  flex-direction: column;
  gap: 40px;
  width: 100%;
  max-width: 480px;
  margin-inline: auto;
  padding: 24px 20px 40px;
}

.acceso {
  display: grid;
  gap: 8px;
}

.acceso__etiqueta {
  margin: 0;
  font-size: var(--text-caption);
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--color-ludovica);
}

.acceso__titulo {
  font-size: clamp(2rem, 6vw, 2.75rem);
  font-weight: 800;
  line-height: 1.05;
  letter-spacing: -0.035em;
  color: var(--color-tinta);
}

.acceso__descripcion {
  margin: 0 0 20px;
  line-height: 1.6;
  color: var(--color-musgo-gris);
}

.formulario {
  display: grid;
  gap: 18px;
}

.campo {
  display: grid;
  gap: 8px;
}

.campo label {
  font-size: var(--text-body-sm);
  font-weight: 600;
  color: var(--color-tinta);
}

.campo input {
  width: 100%;
  min-height: 48px;
  padding: 10px 14px;
  /* Piedra: contorno de control con 3:1 o más (WCAG 1.4.11). */
  border: 1px solid var(--color-piedra);
  border-radius: var(--radius-inputs);
  background-color: var(--color-input);
  color: var(--color-tinta);
  transition: border-color var(--transition);
}

.campo input::placeholder {
  color: var(--color-musgo-gris);
}

.campo input:disabled,
.campo__ver:disabled,
.accion:disabled {
  cursor: wait;
  opacity: 0.65;
}

.error-campo,
.error-general {
  margin: 0;
  color: var(--color-error);
  font-size: var(--text-body-sm);
}

.campo input:hover {
  border-color: var(--color-musgo-gris);
}

.campo input:focus-visible {
  outline: 3px solid color-mix(in srgb, var(--color-ludovica) 35%, transparent);
  outline-offset: 0;
  border-color: var(--color-ludovica);
}

.campo__password {
  position: relative;
}

.campo__password input {
  padding-right: 96px;
}

.campo__ver {
  position: absolute;
  inset: 4px 4px 4px auto;
  min-width: 80px;
  border: 0;
  border-radius: 7px;
  background: transparent;
  font-size: var(--text-body-sm);
  font-weight: 600;
  color: var(--color-ludovica);
  cursor: pointer;
}

.campo__ver:hover {
  background-color: var(--color-niebla-menta);
}

.accion {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  width: 100%;
  min-height: 50px;
  padding: 12px 20px;
  border: 1px solid transparent;
  border-radius: var(--radius-inputs);
  font-weight: 700;
  cursor: pointer;
  transition:
    background-color var(--transition),
    transform 120ms ease;
}

.accion:active:not(:disabled) {
  transform: scale(0.98);
}

.accion--primaria {
  margin-top: 6px;
  background-color: var(--color-ludovica);
  color: var(--color-hueso); /* en oscuro: texto oscuro sobre menta */
}

.accion--primaria:hover {
  background-color: var(--color-bosque);
}

.accion--google {
  border-color: var(--color-plata);
  background-color: var(--color-input);
  color: var(--color-tinta);
  font-weight: 600;
}

.accion--google:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.separador {
  display: flex;
  align-items: center;
  gap: 14px;
  margin: 22px 0 14px;
  font-size: var(--text-caption);
  color: var(--color-musgo-gris);
}

.separador::before,
.separador::after {
  content: '';
  flex: 1;
  border-top: 1px solid var(--color-plata);
}

.pie {
  margin-top: auto;
  padding-top: 24px;
  border-top: 1px solid var(--color-plata);
}

.pie__titulo {
  margin: 0 0 10px;
  font-size: var(--text-caption);
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--color-musgo-gris);
}

.pie__roles {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.pie__roles li {
  padding: 4px 12px;
  border-radius: var(--radius-pills);
  background-color: var(--color-niebla-menta);
  font-size: var(--text-caption);
  font-weight: 600;
  color: var(--color-bosque);
}

.pie__ayuda {
  margin: 14px 0 0;
  font-size: var(--text-body-sm);
  color: var(--color-musgo-gris);
}

/* ---------- Foto del hospital (decorativa) ---------- */
.escena {
  grid-area: escena;
  display: none;
  position: relative;
  isolation: isolate;
  overflow: hidden;
  border-radius: 18px;
  background-color: #0a2e2c;
}

/* Duotono Pino → Salvia sobre la fachada del hospital (misma foto que el admin). */
.escena::before {
  content: '';
  position: absolute;
  inset: 0;
  background: url('@/assets/img/hospital_fondo.jpg') 62% 55% / cover no-repeat;
  filter: grayscale(1) contrast(1.1) brightness(0.78);
  mix-blend-mode: screen;
}

.escena::after {
  content: '';
  position: absolute;
  inset: 0;
  background-color: #86b5ae;
  mix-blend-mode: multiply;
}

/* ---------- Animación de entrada ---------- */
@media (prefers-reduced-motion: no-preference) {
  .acceso,
  .pie {
    animation: aparecer 600ms cubic-bezier(0.16, 1, 0.3, 1) both;
  }

  .pie {
    animation-delay: 100ms;
  }
}

@keyframes aparecer {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
}

/* ---------- Tablet: foto como banda superior ---------- */
@media (min-width: 768px) {
  .login {
    grid-template-areas:
      'marca'
      'escena'
      'acceso';
    grid-template-rows: auto 200px 1fr;
  }

  .marca {
    padding: 24px 32px;
  }

  .escena {
    display: block;
    margin-inline: 16px;
  }

  .login__columna {
    padding-block: 48px;
  }
}

/* ---------- Escritorio: columna + foto enmarcada ---------- */
@media (min-width: 1025px) {
  .login {
    grid-template-columns: minmax(440px, 560px) 1fr;
    grid-template-areas:
      'marca escena'
      'acceso escena';
    grid-template-rows: auto 1fr;
    column-gap: 16px;
    padding: 16px 16px 16px 0;
  }

  .marca {
    padding: 16px 32px;
  }

  .escena {
    margin: 0;
  }

  .login__columna {
    max-width: none;
    margin: 0;
    padding: 24px clamp(32px, 4vw, 64px) 32px;
  }

  .acceso {
    margin-block: auto;
  }

  .pie {
    margin-top: 0;
  }
}
</style>
