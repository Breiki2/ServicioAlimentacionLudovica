import { createRouter, createWebHistory } from 'vue-router'

import {
  RUTA_INICIAL,
  ROL_JEFE_SERVICIO,
  ROL_SECTOR_COMEDOR,
  ROL_SERVICIO_ALIMENTACION,
  type Rol,
} from '@/constants/roles'
import { useAuthStore } from '@/stores/auth'
import { useConfigStore } from '@/stores/config'
import AppLayout from '@/layouts/AppLayout.vue'
import KioskLayout from '@/layouts/KioskLayout.vue'
import LoginView from '@/views/LoginView.vue'

declare module 'vue-router' {
  interface RouteMeta {
    /** Accesible sin sesión. */
    publica?: boolean
    /** Roles habilitados; sin valor = cualquier usuario autenticado. */
    roles?: Rol[]
    titulo?: string
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/login' },
    {
      path: '/login',
      name: 'login',
      component: LoginView,
      meta: { publica: true, titulo: 'Iniciar sesión' },
    },
    {
      path: '/mantenimiento',
      name: 'mantenimiento',
      component: () => import('@/views/MantenimientoView.vue'),
      meta: { publica: true, titulo: 'Mantenimiento' },
    },
    {
      path: '/',
      component: AppLayout,
      children: [
        {
          path: 'pedidos',
          name: 'pedidos',
          component: () => import('@/modules/pedidos/views/PedidosView.vue'),
          meta: { roles: [ROL_JEFE_SERVICIO], titulo: 'Carga de pedidos' },
        },
        {
          path: 'autorizacion',
          name: 'autorizacion',
          component: () => import('@/modules/autorizacion/views/AutorizacionView.vue'),
          meta: { roles: [ROL_SERVICIO_ALIMENTACION], titulo: 'Autorización' },
        },
        {
          path: 'autorizacion/pedidos/:id(\\d+)',
          name: 'autorizacion-detalle',
          component: () => import('@/modules/autorizacion/views/DetalleAutorizacionView.vue'),
          meta: { roles: [ROL_SERVICIO_ALIMENTACION], titulo: 'Detalle del pedido' },
        },
        {
          path: 'autorizacion/cupos',
          name: 'cupos',
          component: () => import('@/modules/autorizacion/views/CuposView.vue'),
          meta: { roles: [ROL_SERVICIO_ALIMENTACION], titulo: 'Cupos' },
        },
        {
          path: 'autorizacion/residentes',
          name: 'almuerzos-residentes',
          component: () => import('@/modules/autorizacion/views/ResidentesView.vue'),
          meta: { roles: [ROL_SERVICIO_ALIMENTACION], titulo: 'Almuerzos de residentes' },
        },
        {
          path: 'reportes',
          name: 'reportes',
          component: () => import('@/modules/reportes/views/ReportesView.vue'),
          meta: { roles: [ROL_SERVICIO_ALIMENTACION], titulo: 'Reportes' },
        },
        {
          path: 'acceso-denegado',
          name: 'acceso-denegado',
          component: () => import('@/views/AccesoDenegadoView.vue'),
          meta: { titulo: 'Acceso denegado' },
        },
      ],
    },
    {
      path: '/kiosco',
      component: KioskLayout,
      children: [
        {
          path: '',
          name: 'kiosco',
          component: () => import('@/modules/entrega/views/KioscoView.vue'),
          meta: { roles: [ROL_SECTOR_COMEDOR], titulo: 'Entrega de comidas' },
        },
        {
          path: 'retiro',
          name: 'kiosco-retiro',
          component: () => import('@/modules/entrega/views/KioscoRetiroView.vue'),
          meta: { roles: [ROL_SECTOR_COMEDOR], titulo: 'Confirmar retiro' },
        },
      ],
    },
    {
      path: '/:ruta(.*)*',
      name: 'no-encontrado',
      component: () => import('@/views/NoEncontradoView.vue'),
      meta: { titulo: 'Página no encontrada' },
    },
  ],
})

router.beforeEach(async (to) => {
  const config = useConfigStore()
  if (config.mensajeMantenimiento && to.name !== 'mantenimiento') {
    return { name: 'mantenimiento', query: { redirect: to.fullPath } }
  }

  const auth = useAuthStore()

  // Con sesión vigente, el login lleva directo a la pantalla inicial del rol.
  if (to.name === 'login' && auth.autenticado) {
    const usuario = await auth.cargarUsuario().catch(() => null)
    return usuario ? RUTA_INICIAL[usuario.rol] : true
  }

  if (to.meta.publica) return true

  const irALogin = () => {
    if (to.name !== 'no-encontrado') auth.rutaDestino = to.fullPath
    return { name: 'login' }
  }

  if (!auth.autenticado) {
    return irALogin()
  }

  const usuario = await auth.cargarUsuario().catch(() => null)
  if (!usuario) {
    // 503 o 401 ya registrados por el cliente HTTP; acá se conserva la ruta destino.
    if (config.mensajeMantenimiento) {
      return { name: 'mantenimiento', query: { redirect: to.fullPath } }
    }
    if (!auth.autenticado) return irALogin()
    return false // error de red/500: el cliente HTTP ya mostró el aviso
  }

  if (to.meta.roles && !to.meta.roles.includes(usuario.rol)) {
    return { name: 'acceso-denegado' }
  }
  return true
})

router.afterEach((to) => {
  document.title = to.meta.titulo ? `${to.meta.titulo} · Ludovica` : 'Ludovica'
})

export default router
