<script setup lang="ts">
function fechaVisible(fecha: string) {
  const [anio, mes, dia] = fecha.slice(0, 10).split('-')
  return dia && mes && anio ? `${dia}/${mes}/${anio}` : fecha
}

import { ref } from 'vue'
import { Button } from '@/components/ui/button'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '@/components/ui/alert-dialog'

defineProps<{
  abierto: boolean
  cargando: boolean
  error: string
  pedido: any | null
  procesando?: boolean
}>()

const emit = defineEmits<{
  (e: 'cerrar'): void
  (e: 'cambiar-dia', id: number): void
  (e: 'editar'): void
  (e: 'eliminar', id: number): void
}>()

const confirmarEliminacion = ref(false)
</script>

<template>
  <div v-if="abierto" class="modal-overlay" role="dialog" aria-modal="true" aria-labelledby="modal-titulo">
    <div class="modal-contenido">
      <header class="modal-header">
        <h3 id="modal-titulo">Detalle del Pedido</h3>
        <Button variant="outline" size="sm" type="button" @click="emit('cerrar')">Cerrar</Button>
      </header>

      <div v-if="cargando" class="cargando">Cargando detalle del pedido…</div>
      <div v-else-if="error" class="error">{{ error }}</div>
      <div v-else-if="pedido" class="cuerpo">
        <div class="meta">
          <div><strong>Fecha de entrega:</strong> {{ pedido.fecha_pedido }}</div>
          <template v-if="pedido.programacion && pedido.programacion.periodicidad !== 'diaria'">
            <div><strong>Periodicidad:</strong> {{ pedido.programacion.periodicidad }}</div>
            <div><strong>Período:</strong> {{ pedido.programacion.fecha_inicio }} al {{ pedido.programacion.fecha_fin }}</div>
            <div><strong>Días registrados:</strong> {{ pedido.programacion.total_dias }}</div>
          </template>
          <div><strong>Estado:</strong> <span class="estado-badge">{{ pedido.estado.nombre }}</span></div>
          <div v-if="pedido.sector"><strong>Sector:</strong> {{ pedido.sector.nombre }}</div>
        </div>

        <nav v-if="pedido.programacion?.dias?.length > 1" class="dias-serie" aria-label="Días de la serie">
          <strong>Día que estás viendo:</strong>
          <Button
            v-for="dia in pedido.programacion.dias"
            :key="dia.id"
            :variant="dia.id === pedido.id ? 'blue' : 'outline'"
            size="touch"
            type="button"
            :aria-current="dia.id === pedido.id ? 'date' : undefined"
            :disabled="procesando"
            @click="dia.id !== pedido.id && emit('cambiar-dia', dia.id)"
          >
            {{ fechaVisible(dia.fecha) }}
          </Button>
        </nav>

        <div v-if="pedido.programacion?.periodicidad !== 'diaria' && pedido.programacion?.excluidos?.length" class="excluidos-detalle">
          <strong>Días excluidos:</strong>
          <span v-for="fecha in pedido.programacion.excluidos" :key="fecha" class="chip chip--excluido">{{ fecha }}</span>
        </div>

        <div v-if="pedido.motivo_rechazo" class="motivo-rechazo" role="alert">
          <strong>Motivo de rechazo:</strong>
          <p>{{ pedido.motivo_rechazo }}</p>
        </div>

        <div class="resumen-cantidades">
          <div class="resumen-caja">
            <h4>Cantidades pedidas</h4>
            <p class="total-destacado">{{ pedido.cantidades_pedidas?.total ?? 0 }}</p>
            <div class="desglose" v-if="pedido.cantidades_pedidas?.por_comida?.length">
              <span v-for="item in pedido.cantidades_pedidas.por_comida" :key="item.id" class="chip">
                {{ item.nombre }}: {{ item.cantidad }}
              </span>
            </div>
          </div>

          <div class="resumen-caja" :class="{ 'solo-lectura': true }">
            <h4>Cantidades autorizadas (solo lectura)</h4>
            <template v-if="pedido.cantidades_autorizadas">
              <p class="total-destacado autorizadas">{{ pedido.cantidades_autorizadas.total }}</p>
              <div class="desglose" v-if="pedido.cantidades_autorizadas?.por_comida?.length">
                <span v-for="item in pedido.cantidades_autorizadas.por_comida" :key="item.id" class="chip chip--aut">
                  {{ item.nombre }}: {{ item.cantidad }}
                </span>
              </div>
            </template>
            <p v-else class="sin-revisar">Aún no revisado por Servicio de Alimentación</p>
          </div>
        </div>

        <div class="solicitudes-listado">
          <h4>Personas y viandas solicitadas</h4>
          <div class="tabla-contenedor">
            <table class="tabla">
              <thead>
                <tr>
                  <th>Persona</th>
                  <th>DNI</th>
                  <th>Comida</th>
                  <th>Menú</th>
                  <th>Condición</th>
                  <th>Autorización</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="sol in pedido.personas" :key="sol.solicitud_id">
                  <td>{{ sol.persona.apellido }}, {{ sol.persona.nombre }}</td>
                  <td>{{ sol.persona.dni }}</td>
                  <td>{{ sol.comida.nombre }}</td>
                  <td><span class="chip-menu">{{ sol.tipo_menu.nombre }}</span></td>
                  <td>
                    <span class="condicion" :class="sol.clasificacion === 'excepcion' ? 'condicion--excepcion' : 'condicion--regular'">
                      {{ sol.clasificacion ?? 'Regular' }}
                    </span>
                  </td>
                  <td>
                    <span v-if="sol.autorizacion" class="badge-aut" :class="sol.autorizacion.autorizada ? 'badge-aut--ok' : 'badge-aut--no'">
                      {{ sol.autorizacion.autorizada ? 'Autorizada' : 'Rechazada' }}
                    </span>
                    <span v-else class="badge-aut badge-aut--pend">Pendiente</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <footer class="modal-footer">
        <p v-if="pedido && !cargando && !pedido.modificable" class="aviso-lectura" role="note">
          Solo se pueden modificar o eliminar pedidos confirmados antes del horario de corte.
        </p>
        <template v-if="pedido && !cargando && pedido.modificable">
          <Button variant="red" size="touch" type="button" :disabled="procesando" @click="confirmarEliminacion = true">
            {{ pedido.programacion_id ? 'Eliminar este día' : 'Eliminar pedido' }}
          </Button>
          <Button variant="blue" size="touch" type="button" :disabled="procesando" @click="emit('editar')">
            {{ pedido.programacion_id ? 'Editar este día' : 'Editar pedido' }}
          </Button>
        </template>
        <Button variant="outline" type="button" @click="emit('cerrar')">Cerrar</Button>
      </footer>

      <AlertDialog v-model:open="confirmarEliminacion">
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>¿Eliminar el pedido del {{ pedido ? fechaVisible(pedido.fecha_pedido) : '' }}?</AlertDialogTitle>
            <AlertDialogDescription>
              Se retiran todas sus solicitudes.
              <template v-if="pedido?.programacion_id"> Los demás días de la serie se conservan.</template>
              Esta acción no se puede deshacer.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel class="min-h-12">Volver</AlertDialogCancel>
            <AlertDialogAction class="min-h-12" :disabled="procesando" @click="emit('eliminar', pedido.id)">Eliminar</AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(10, 46, 44, 0.4);
  backdrop-filter: blur(2px);
  display: grid;
  place-items: center;
  z-index: 50;
  padding: 16px;
}
.modal-contenido {
  background: var(--color-hueso);
  border: 1px solid var(--color-plata);
  border-radius: var(--radius-cards);
  width: 100%;
  max-width: 820px;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
}
.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 24px;
  border-bottom: 1px solid var(--color-plata);
}
.modal-header h3 {
  margin: 0;
  font-size: var(--text-heading-sm);
  color: var(--color-tinta);
}
.cuerpo {
  padding: 24px;
  overflow-y: auto;
  display: grid;
  gap: 20px;
}
.meta {
  display: flex;
  flex-wrap: wrap;
  gap: 16px 28px;
  padding: 14px 18px;
  background: var(--color-brote);
  border-radius: var(--radius-cards);
  border: 1px solid var(--color-plata);
  font-size: var(--text-body-sm);
}
.estado-badge {
  text-transform: capitalize;
  font-weight: 600;
}
.motivo-rechazo {
  padding: 14px 18px;
  border-left: 4px solid var(--color-error);
  background: #fdf2f2;
  border-radius: 4px;
  color: var(--color-tinta);
}
.motivo-rechazo p {
  margin: 6px 0 0;
  color: var(--color-error);
  font-weight: 500;
}
.resumen-cantidades {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.resumen-caja {
  padding: 16px;
  border: 1px solid var(--color-plata);
  border-radius: var(--radius-cards);
  background: var(--color-hueso);
}
.resumen-caja h4 {
  margin: 0 0 8px;
  font-size: var(--text-body-sm);
  color: var(--color-musgo-gris);
}
.total-destacado {
  font-size: 28px;
  font-weight: 700;
  margin: 0 0 10px;
  color: var(--color-tinta);
}
.total-destacado.autorizadas {
  color: var(--color-success);
}
.desglose {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.chip {
  padding: 2px 8px;
  border-radius: var(--radius-pills);
  background: var(--color-niebla-menta);
  font-size: 12px;
  color: var(--color-bosque);
}
.chip--aut {
  background: var(--color-menta-palida);
  color: var(--color-success);
}
.sin-revisar {
  margin: 8px 0 0;
  font-size: var(--text-body-sm);
  color: var(--color-musgo-gris);
  font-style: italic;
}
.excluidos-detalle {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  color: var(--color-tinta);
}
.chip--excluido { background: color-mix(in srgb, var(--color-error) 14%, transparent); color: var(--color-error); }
.solicitudes-listado h4 {
  margin: 0 0 10px;
  font-size: var(--text-body-sm);
  color: var(--color-tinta);
}
.tabla-contenedor {
  border: 1px solid var(--color-plata);
  border-radius: var(--radius-cards);
  overflow-x: auto;
}
.tabla {
  width: 100%;
  border-collapse: collapse;
  font-size: var(--text-body-sm);
  text-align: left;
}
.tabla th, .tabla td {
  padding: 10px 14px;
  border-bottom: 1px solid var(--color-plata);
}
.tabla th {
  background: var(--color-brote);
  font-weight: 600;
  color: var(--color-tinta);
}
.chip-menu {
  padding: 2px 8px;
  border-radius: var(--radius-pills);
  background: var(--color-menta-palida);
  font-size: 11px;
}
.condicion {
  padding: 2px 8px;
  border-radius: var(--radius-pills);
  font-size: 11px;
  font-weight: 600;
  text-transform: capitalize;
}
.condicion--regular {
  background: var(--color-rocio);
  color: var(--color-bosque);
}
.condicion--excepcion {
  background: var(--color-ambar);
  color: var(--color-pino);
}
.badge-aut {
  padding: 2px 8px;
  border-radius: var(--radius-pills);
  font-size: 11px;
  font-weight: 600;
}
.badge-aut--ok { background: #dcfce7; color: #166534; }
.badge-aut--no { background: #fee2e2; color: #991b1b; }
.badge-aut--pend { background: #f3f4f6; color: #4b5563; }
.modal-footer {
  padding: 14px 24px;
  border-top: 1px solid var(--color-plata);
  display: flex;
  justify-content: flex-end;
}
@media (max-width: 767px) {
  .resumen-cantidades {
    grid-template-columns: 1fr;
  }
}
/* HU-18/19: acciones por día del pedido. */
.modal-footer { flex-wrap: wrap; align-items: center; gap: 12px; }
.aviso-lectura { margin: 0 auto 0 0; color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.dias-serie { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
@media (max-width: 767px) {
  .modal-footer > button { flex: 1 1 100%; }
}
</style>
