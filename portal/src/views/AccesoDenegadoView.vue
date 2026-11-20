<script setup lang="ts">
import { useRouter } from 'vue-router'
import { Button } from '@/components/ui/button'
import EstadoVacio from '@/components/EstadoVacio.vue'
import { RUTA_INICIAL } from '@/constants/roles'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

async function volverAlInicio() {
  const usuario = await auth.cargarUsuario().catch(() => null)
  await router.replace(usuario ? RUTA_INICIAL[usuario.rol] : { name: 'login' })
}
</script>

<template>
  <section aria-labelledby="titulo-denegado">
    <h1 id="titulo-denegado" class="visualmente-oculto">Acceso denegado</h1>
    <EstadoVacio
      titulo="Acceso denegado"
      descripcion="Tu rol no tiene permiso para ver esta sección."
    >
      <Button variant="blue" size="touch" type="button" @click="volverAlInicio">
        Volver al inicio
      </Button>
    </EstadoVacio>
  </section>
</template>
