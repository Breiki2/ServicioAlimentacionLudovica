<script setup lang="ts">
function fechaVisible(fecha: string) {
  const [anio, mes, dia] = fecha.slice(0, 10).split('-')
  return dia && mes && anio ? `${dia}/${mes}/${anio}` : fecha
}

import { onUnmounted, ref, watch } from 'vue'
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
import EtiquetaSolicitud from './EtiquetaSolicitud.vue'


const props = defineProps<{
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

let estilosScrollAnteriores = { body: '', root: '' }
let scrollBloqueado = false
function cerrarConEscape(event: KeyboardEvent) {
  if (event.key === 'Escape' && props.abierto) {
    event.preventDefault()
    emit('cerrar')
  }
}

watch(() => props.abierto, (abierto) => {
  if (abierto) {
    estilosScrollAnteriores = {
      body: document.body.style.overflow,
      root: document.documentElement.style.overflow,
    }
    document.body.style.overflow = 'hidden'
    document.documentElement.style.overflow = 'hidden'
    scrollBloqueado = true
    document.addEventListener('keydown', cerrarConEscape, true)
  } else if (scrollBloqueado) {
    document.body.style.overflow = estilosScrollAnteriores.body
    document.documentElement.style.overflow = estilosScrollAnteriores.root
    scrollBloqueado = false
    document.removeEventListener('keydown', cerrarConEscape, true)
  }
}, { immediate: true })

onUnmounted(() => {
  if (scrollBloqueado) {
    document.body.style.overflow = estilosScrollAnteriores.body
    document.documentElement.style.overflow = estilosScrollAnteriores.root
  }
  document.removeEventListener('keydown', cerrarConEscape, true)
})

if (import.meta.hot) import.meta.hot.dispose(() => {
  if (scrollBloqueado) {
    document.body.style.overflow = estilosScrollAnteriores.body
    document.documentElement.style.overflow = estilosScrollAnteriores.root
  }
  document.removeEventListener('keydown', cerrarConEscape, true)
})
const confirmarEliminacion = ref(false)
</script>

<template>
  <div v-if="abierto" class="modal-overlay" role="dialog" aria-modal="true" aria-labelledby="modal-titulo">
    <div class="modal-contenido">
      <header class="modal-header">
        <h3 id="modal-titulo">Detalle del Pedido</h3>
        <Button variant="red" size="sm" type="button" @click="emit('cerrar')">Cerrar</Button>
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
          <h4>Personas y viandas solicitadas <span>({{ (pedido.personas ?? []).length }} solicitudes)</span></h4>
          <div class="tabla-contenedor">
            <table class="tabla">
              <thead>
                <tr>
                  <th scope="col">Persona</th>
                  <th scope="col">DNI</th>
                  <th scope="col">Comida</th>
                  <th scope="col">Menú</th>
                  <th scope="col">Condición</th>
                  <th scope="col">Autorización</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="sol in pedido.personas ?? []" :key="sol.solicitud_id">
                  <td data-label="Persona">{{ sol.persona.apellido }}, {{ sol.persona.nombre }}</td>
                  <td data-label="DNI">{{ sol.persona.dni }}</td>
                  <td data-label="Comida">{{ sol.comida.nombre }}</td>
                  <td data-label="Menú"><EtiquetaSolicitud tipo="menu" :texto="sol.tipo_menu.nombre" /></td>
                  <td data-label="Condición"><EtiquetaSolicitud tipo="condicion" :texto="sol.clasificacion === 'excepcion' ? 'Excepción' : 'Regular'" :estado="sol.clasificacion ?? 'regular'" /></td>
                  <td data-label="Autorización">
                    <EtiquetaSolicitud tipo="autorizacion" :texto="sol.autorizacion ? (sol.autorizacion.autorizada ? 'Autorizada' : 'No autorizada') : 'Pendiente'" :estado="sol.autorizacion ? (sol.autorizacion.autorizada ? 'autorizada' : 'rechazada') : 'pendiente'" />
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <footer v-if="pedido && !cargando" class="modal-footer">
        <p v-if="!pedido.modificable" class="aviso-lectura" role="note">
          Solo se pueden modificar o eliminar pedidos confirmados antes del horario de corte.
        </p>
        <template v-else>
          <Button variant="red" size="touch" type="button" :disabled="procesando" @click="confirmarEliminacion = true">
            {{ pedido.programacion_id ? 'Eliminar este día' : 'Eliminar pedido' }}
          </Button>
          <Button variant="blue" size="touch" type="button" :disabled="procesando" @click="emit('editar')">
            {{ pedido.programacion_id ? 'Editar este día' : 'Editar pedido' }}
          </Button>
        </template>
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
  overscroll-behavior: contain;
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
  flex: 1;
  min-height: 0;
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
  background: var(--color-rocio);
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
.solicitudes-listado h4 span { color: var(--color-musgo-gris); font-weight: 400; }
.tabla-contenedor {
  border: 1px solid var(--color-plata);
  border-radius: var(--radius-cards);
  max-height: min(52vh, 520px);
  overflow: auto;
  overscroll-behavior: contain;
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
.tabla thead { position: sticky; top: 0; z-index: 1; }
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
  .tabla thead { display: none; }
  .tabla tr { display: grid; gap: 6px; padding: 12px; border-bottom: 1px solid var(--color-plata); }
  .tabla td { display: flex; gap: 8px; align-items: flex-start; padding: 0; border-bottom: 0; }
  .tabla td::before { content: attr(data-label) ':'; min-width: 92px; color: var(--color-musgo-gris); font-weight: 600; }
}
/* HU-18/19: acciones por día del pedido. */
.modal-footer { flex-wrap: wrap; align-items: center; gap: 12px; }
.aviso-lectura { margin: 0 auto 0 0; color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.dias-serie { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
@media (max-width: 767px) {
  .modal-footer > button { flex: 1 1 100%; }
}
</style>
