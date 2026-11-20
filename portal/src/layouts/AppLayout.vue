<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'

import {
  ROL_JEFE_SERVICIO,
  ROL_SERVICIO_ALIMENTACION,
  type Rol,
} from '@/constants/roles'
import logo from '@/assets/img/logo-ludovica.webp'
import {
  AlertDialog,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '@/components/ui/alert-dialog'
import { Button } from '@/components/ui/button'
import ThemeToggle from '@/components/ThemeToggle.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()
const confirmarCierre = ref(false)
const cerrandoSesion = ref(false)

// Ocultar opciones es solo visual: los permisos los controlan los guards y la API.
const OPCIONES: { to: string; texto: string; roles: Rol[] }[] = [
  { to: '/pedidos?seccion=historico', texto: 'Histórico', roles: [ROL_JEFE_SERVICIO] },
  { to: '/pedidos?seccion=nuevo', texto: 'Nuevo pedido', roles: [ROL_JEFE_SERVICIO] },
  { to: '/pedidos?seccion=personal', texto: 'Personal', roles: [ROL_JEFE_SERVICIO] },
  { to: '/autorizacion', texto: 'Autorizaciones', roles: [ROL_SERVICIO_ALIMENTACION] },
  { to: '/autorizacion/cupos', texto: 'Gestionar cupos', roles: [ROL_SERVICIO_ALIMENTACION] },
  { to: '/autorizacion/residentes', texto: 'Almuerzos de residentes', roles: [ROL_SERVICIO_ALIMENTACION] },
  { to: '/reportes', texto: 'Reportes', roles: [ROL_SERVICIO_ALIMENTACION] },
]

const opciones = computed(() =>
  OPCIONES.filter((o) => auth.usuario && o.roles.includes(auth.usuario.rol)),
)

async function cerrarSesion(): Promise<void> {
  if (cerrandoSesion.value) return
  cerrandoSesion.value = true
  try {
    await auth.logout()
  } catch {
    // El interceptor HTTP ya avisó el error; la sesión local quedó limpia.
  } finally {
    confirmarCierre.value = false
    await router.push({ name: 'login' })
    cerrandoSesion.value = false
  }
}
</script>

<template>
  <div class="app" :class="{ 'app--alimentacion': auth.usuario?.rol === ROL_SERVICIO_ALIMENTACION }">
    <header class="barra">
      <div class="barra__interior contenedor">
        <RouterLink to="/" class="marca">
          <img :src="logo" alt="" width="32" height="32" class="marca__logo" />
          <span>Hospital de Niños Sor María Ludovica</span>
        </RouterLink>

        <nav class="menu" aria-label="Navegación principal">
          <RouterLink
            v-for="opcion in opciones"
            :key="opcion.to"
            :to="opcion.to"
            class="menu__enlace"
            :class="{ 'menu__enlace--activo': opcion.to.startsWith('/pedidos?') ? route.path === '/pedidos' && (route.query.seccion || 'historico') === opcion.to.split('=')[1] : opcion.to === '/autorizacion' ? route.path === opcion.to || route.path.startsWith('/autorizacion/pedidos/') : route.path === opcion.to }"
          >
            {{ opcion.texto }}
          </RouterLink>
        </nav>

        <div v-if="auth.usuario" class="cuenta">
          <p class="cuenta__datos">
            <span class="cuenta__nombre">{{ auth.usuario.nombre }} {{ auth.usuario.apellido }}</span>
            <span class="cuenta__rol">
              {{ auth.usuario.rol }}<template v-if="auth.usuario.sector">
                · {{ auth.usuario.sector.nombre }}</template
              >
            </span>
          </p>
          <ThemeToggle />
          <button type="button" class="boton boton--fantasma" @click="confirmarCierre = true">
            Cerrar sesión
          </button>
        </div>
      </div>
    </header>

    <main class="contenido contenedor">
      <RouterView />
    </main>

    <AlertDialog
      :open="confirmarCierre"
      @update:open="(abierto) => { if (!abierto && !cerrandoSesion) confirmarCierre = false }"
    >
      <AlertDialogContent class="border border-[var(--color-plata)] bg-[var(--color-hueso)] p-6 text-[var(--color-tinta)] dark:border-[#2e4a47]">
        <AlertDialogHeader>
          <AlertDialogTitle class="w-full text-center text-[length:var(--text-heading-sm)] font-bold text-[var(--color-bosque)]">
            ¿Cerrar sesión?
          </AlertDialogTitle>
          <AlertDialogDescription class="w-full text-center text-[var(--color-musgo-gris)]">
            Se cerrará tu sesión actual.
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter class="mx-0 mb-0 items-center justify-center border-0 bg-transparent p-0 pt-2 sm:justify-center">
          <Button
            type="button"
            variant="outline"
            size="touch"
            class="min-w-12 touch-manipulation border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:hover:bg-[#2d504b]"
            :disabled="cerrandoSesion"
            @click="confirmarCierre = false"
          >Cancelar</Button>
          <Button
            type="button"
            variant="red"
            size="touch"
            class="min-w-12 touch-manipulation font-bold"
            :disabled="cerrandoSesion"
            @click="cerrarSesion"
          >{{ cerrandoSesion ? 'Cerrando…' : 'Cerrar sesión' }}</Button>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  </div>
</template>

<style scoped>
.app--alimentacion { --page-max-width: 1680px; }
.app {
  min-height: 100vh;
  min-height: 100dvh;
  display: flex;
  flex-direction: column;
}

.barra {
  background-color: var(--color-navbar);
  color: #fafcfb;
}

.barra__interior {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px 24px;
  min-height: 64px;
  padding-block: 8px;
}

.marca {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  max-width: 260px;
  font-size: 0.9375rem;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.01em;
  color: inherit;
  text-decoration: none;
}

.marca__logo {
  flex: none;
  padding: 3px;
  border-radius: 8px;
  background-color: #ffffff;
}

.menu {
  display: flex;
  gap: 4px;
  flex: 1;
  flex-wrap: wrap;
}

.menu__enlace {
  display: inline-flex;
  align-items: center;
  min-height: var(--touch-target);
  padding-inline: 12px;
  color: inherit;
  font-weight: 500;
  text-decoration: none;
  opacity: 0.85;
  border-bottom: 2px solid transparent;
}

.menu__enlace:hover,
.menu__enlace--activo {
  opacity: 1;
  border-bottom-color: var(--color-menta);
}

.cuenta {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-left: auto;
}

.cuenta__datos {
  display: grid;
  min-width: 0;
  overflow-wrap: anywhere;
  margin: 0;
  text-align: right;
  line-height: 1.3;
}

@media (min-width: 768px) and (max-width: 1024px) {
  .menu { order: 3; flex: 1 0 100%; }
  .cuenta { min-width: 0; }
}

.cuenta__nombre {
  font-weight: 500;
}

.cuenta__rol {
  font-size: var(--text-caption);
  color: rgb(250 252 251 / 75%); /* Salvia oscura no llega a 4.5:1 sobre Pino */
}

.boton--fantasma {
  padding-inline: 16px;
  border-color: currentColor;
  background: transparent;
  color: inherit;
}

.boton--fantasma:hover {
  background: color-mix(in srgb, currentColor 12%, transparent);
}

.contenido {
  flex: 1;
  min-width: 0;
  padding-block: 32px;
}

/* En móvil, la navegación queda debajo de la barra de identidad. */
@media (max-width: 767px) {
  .barra__interior { gap: 8px 12px; }

  .marca {
    order: 1;
    flex: 1 1 100%;
    max-width: 260px;
  }

  .menu {
    position: static;
    order: 3;
    flex: 1 0 100%;
    justify-content: flex-start;
    gap: 4px;
    flex-wrap: nowrap;
    overflow-x: auto;
    border-top: 1px solid rgb(255 255 255 / 12%);
    scrollbar-width: none;
  }
  .menu::-webkit-scrollbar { display: none; }

  .menu__enlace {
    flex: 0 0 auto;
    justify-content: center;
    min-width: var(--touch-target);
    padding-inline: 12px;
    font-size: var(--text-body-sm);
    text-align: center;
    border-bottom: 0;
    border-top: 0;
    border-bottom: 2px solid transparent;
  }

  .menu__enlace--activo {
    border-bottom-color: var(--color-menta);
  }

  /* Nombre, rol y sector siguen visibles (requisito), en una segunda fila. */
  .cuenta {
    order: 2;
    width: 100%;
    min-width: 0;
    flex-wrap: wrap;
    justify-content: space-between;
    margin-left: 0;
  }

  .cuenta__datos {
    min-width: 0;
    flex: 1 1 auto;
    text-align: left;
  }

  .contenido {
    padding-block: 20px;
  }
}
</style>
