<script setup lang="ts">
import { ref, watch } from 'vue'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import { Button } from '@/components/ui/button'
import { formatearFecha } from '../periodos'
import { resumenAutorizaciones } from '../services/autorizacionService'

interface Opcion { id: number; nombre: string }
interface Grupo { grupo: number | string; pedidas: number; autorizadas: number; diferencia: number }
type Agrupamiento = 'sector' | 'dia' | 'comida' | 'tipo_menu'

// Los totales los calcula el backend (resúmenes); acá solo se ponen nombres a los grupos.
const props = defineProps<{
  desde: string
  hasta: string
  sectorId?: number
  tipoComidaId?: number
  tipoMenuId?: number
  sectores: Opcion[]
  comidas: Opcion[]
  menus: Opcion[]
}>()

const AGRUPAMIENTOS: { clave: Agrupamiento; titulo: string; columna: string }[] = [
  { clave: 'sector', titulo: 'Por sector', columna: 'Sector' },
  { clave: 'dia', titulo: 'Por fecha', columna: 'Fecha' },
  { clave: 'comida', titulo: 'Por comida', columna: 'Comida' },
  { clave: 'tipo_menu', titulo: 'Por tipo de menú', columna: 'Menú' },
]

const grupos = ref<Partial<Record<Agrupamiento, Grupo[]>>>({})
const cargando = ref(false)
const error = ref(false)
let consulta = 0

function nombreDe(agrupamiento: Agrupamiento, grupo: number | string): string {
  if (agrupamiento === 'dia') return formatearFecha(String(grupo))
  const catalogo = { sector: props.sectores, comida: props.comidas, tipo_menu: props.menus }[agrupamiento]
  return catalogo.find((opcion) => opcion.id === grupo)?.nombre ?? `#${grupo}`
}

async function cargar() {
  const actual = ++consulta
  cargando.value = true
  error.value = false
  const filtros = {
    fecha_desde: props.desde,
    fecha_hasta: props.hasta,
    sector_id: props.sectorId,
    tipo_comida_id: props.tipoComidaId,
    tipo_menu_id: props.tipoMenuId,
  }
  try {
    const respuestas = await Promise.all(
      AGRUPAMIENTOS.map(({ clave }) => resumenAutorizaciones({ ...filtros, agrupamiento: clave })),
    )
    if (actual !== consulta) return
    grupos.value = Object.fromEntries(
      AGRUPAMIENTOS.map(({ clave }, indice) => [clave, respuestas[indice]!.data.grupos as Grupo[]]),
    )
  } catch {
    if (actual === consulta) error.value = true
  } finally {
    if (actual === consulta) cargando.value = false
  }
}

watch(
  () => [props.desde, props.hasta, props.sectorId, props.tipoComidaId, props.tipoMenuId],
  cargar,
  { immediate: true },
)
</script>

<template>
  <section class="totales" aria-labelledby="titulo-totales">
    <h3 id="titulo-totales">Totales del período</h3>
    <p class="nota">Comidas pedidas y autorizadas de todos los estados, con los filtros de sector, comida y menú aplicados.</p>
    <CargandoIndicador v-if="cargando" texto="Calculando totales…" />
    <p v-else-if="error" class="error" role="alert">
      No se pudieron calcular los totales.
      <Button variant="outline" class="control-tactil" type="button" @click="cargar">Reintentar</Button>
    </p>
    <div v-else class="grilla">
      <div v-for="agrupamiento in AGRUPAMIENTOS" :key="agrupamiento.clave" class="tabla-contenedor">
        <table class="tabla">
          <caption>{{ agrupamiento.titulo }}</caption>
          <thead>
            <tr>
              <th scope="col">{{ agrupamiento.columna }}</th>
              <th scope="col">Pedidas</th>
              <th scope="col">Autorizadas</th>
              <th scope="col">Diferencia</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="fila in grupos[agrupamiento.clave] ?? []" :key="String(fila.grupo)">
              <th scope="row">{{ nombreDe(agrupamiento.clave, fila.grupo) }}</th>
              <td>{{ fila.pedidas }}</td>
              <td>{{ fila.autorizadas }}</td>
              <td>{{ fila.diferencia }}</td>
            </tr>
            <tr v-if="!(grupos[agrupamiento.clave] ?? []).length">
              <td colspan="4" class="sin-datos">Sin datos en el período.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</template>

<style scoped>
.totales { display: grid; gap: 12px; padding: 20px; }
.totales h3 { margin: 0; }
.nota { margin: 0; font-size: var(--text-body-sm); color: var(--color-musgo-gris); }
.error { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0; color: var(--color-error); }
.control-tactil { min-height: 48px; min-width: 48px; }
.grilla { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); grid-template-rows: repeat(3, auto); gap: 16px; align-items: start; }
.tabla-contenedor { overflow-x: auto; padding: 16px; border: 1px solid var(--color-plata); border-radius: var(--radius-cards); background: var(--color-brote); }
.tabla-contenedor:first-child { grid-column: 1; grid-row: 1 / 4; }
.tabla-contenedor:not(:first-child) { grid-column: 2; }
.tabla { width: 100%; border-collapse: collapse; font-size: var(--text-body-sm); }
.tabla caption { padding-bottom: 6px; font-weight: 700; text-align: left; }
.tabla th, .tabla td { padding: 8px 6px; border-bottom: 1px solid var(--color-plata); text-align: left; }
.tabla td { text-align: right; }
.tabla thead th { color: var(--color-musgo-gris); }
.tabla thead th:not(:first-child) { text-align: right; }
.tabla tbody th { font-weight: 600; }
.sin-datos { text-align: left !important; color: var(--color-musgo-gris); }
@media (max-width: 1024px) { .grilla { grid-template-columns: 1fr; grid-template-rows: none; } .tabla-contenedor:first-child, .tabla-contenedor:not(:first-child) { grid-column: auto; grid-row: auto; } }
</style>
