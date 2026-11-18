<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ListadoPedidos from '../components/ListadoPedidos.vue'
import FormularioPedido from '../components/FormularioPedido.vue'
import PersonalSector from '../components/PersonalSector.vue'

const route = useRoute()
const router = useRouter()
const tabActiva = computed(() => route.query.seccion === 'nuevo' || route.query.seccion === 'personal' ? route.query.seccion : 'historico')

function irA(seccion: 'historico' | 'nuevo') {
  void router.push({ name: 'pedidos', query: { seccion } })
}

function onPedidoCreado() {
  irA('historico')
}
</script>

<template>
  <section class="modulo-pedidos" aria-labelledby="titulo-principal">
    <header class="encabezado-principal">
      <div>
        <p class="ceja">Módulo Jefe de Servicio</p>
        <h1 id="titulo-principal">Gestión de <em class="destacado">Pedidos y Personal</em></h1>
      </div>
    </header>
    <div class="contenido-tab">
      <ListadoPedidos v-if="tabActiva === 'historico'" @nuevo="irA('nuevo')" />
      <FormularioPedido v-else-if="tabActiva === 'nuevo'" @cancelar="irA('historico')" @creado="onPedidoCreado" />
      <PersonalSector v-else />
    </div>
  </section>
</template>

<style scoped>
.modulo-pedidos { display: grid; gap: 24px; }
.encabezado-principal { display: flex; align-items: flex-end; justify-content: space-between; flex-wrap: wrap; gap: 20px; border-bottom: 1px solid var(--color-plata); padding-bottom: 16px; }
.encabezado-principal h1 { margin-top: 6px; font-size: var(--text-heading-lg); }
.ceja { margin: 0; color: var(--color-musgo-gris); font-size: var(--text-caption); font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }
.destacado { font-style: normal; color: var(--color-ludovica); }
.contenido-tab { min-height: 400px; }
@media (max-width: 767px) { .encabezado-principal { flex-direction: column; align-items: stretch; } }
</style>
