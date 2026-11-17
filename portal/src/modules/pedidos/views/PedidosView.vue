<script setup lang="ts">
import { ref } from 'vue'
import ListadoPedidos from '../components/ListadoPedidos.vue'
import FormularioPedido from '../components/FormularioPedido.vue'
import PersonalSector from '../components/PersonalSector.vue'

const tabActiva = ref<'pedidos' | 'nuevo' | 'personal'>('pedidos')

function onPedidoCreado() {
  tabActiva.value = 'pedidos'
}
</script>

<template>
  <section class="modulo-pedidos" aria-labelledby="titulo-principal">
    <header class="encabezado-principal">
      <div>
        <p class="ceja">Módulo Jefe de Servicio</p>
        <h1 id="titulo-principal">Gestión de <em class="destacado">Pedidos y Personal</em></h1>
      </div>
      <nav class="pestanas" aria-label="Secciones de pedidos">
        <button type="button" class="pestana" :class="{ 'pestana--activa': tabActiva === 'pedidos' }" @click="tabActiva = 'pedidos'">Histórico de Pedidos</button>
        <button type="button" class="pestana" :class="{ 'pestana--activa': tabActiva === 'nuevo' }" @click="tabActiva = 'nuevo'">Nuevo Pedido</button>
        <button type="button" class="pestana" :class="{ 'pestana--activa': tabActiva === 'personal' }" @click="tabActiva = 'personal'">Personal del Sector</button>
      </nav>
    </header>
    <div class="contenido-tab">
      <ListadoPedidos v-if="tabActiva === 'pedidos'" @nuevo="tabActiva = 'nuevo'" />
      <FormularioPedido v-else-if="tabActiva === 'nuevo'" @cancelar="tabActiva = 'pedidos'" @creado="onPedidoCreado" />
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
.pestanas { display: flex; gap: 8px; background: var(--color-brote); padding: 4px; border-radius: var(--radius-pills); border: 1px solid var(--color-plata); }
.pestana { background: none; border: none; padding: 8px 18px; border-radius: var(--radius-pills); font-size: var(--text-body-sm); font-weight: 600; color: var(--color-musgo-gris); cursor: pointer; transition: all .2s ease; }
.pestana:hover { color: var(--color-tinta); background: var(--color-rocio); }
.pestana--activa, .pestana--activa:hover { color: var(--color-tinta); background: var(--color-hueso); }
.pestana:focus-visible { outline: 2px solid var(--color-menta); outline-offset: 2px; }
.contenido-tab { min-height: 400px; }
@media (max-width: 767px) { .encabezado-principal { flex-direction: column; align-items: stretch; } .pestanas { flex-direction: column; border-radius: var(--radius-cards); } .pestana { text-align: center; } }
</style>
