<script setup lang="ts">
import { Button } from '@/components/ui/button'
import SurfacePanel from '@/components/SurfacePanel.vue'
import { Table, TableBody, TableCaption, TableCell, TableFooter, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import type { ResumenIndicadores } from '../datosGraficos'

defineProps<{ datos: ResumenIndicadores; agrupamiento: string; exportando: boolean }>()
defineEmits<{ exportar: [] }>()
const campos = [
  ['pedidas', 'Pedidas'], ['regulares', 'Pedidas regulares'],
  ['excepciones', 'Pedidas por excepción'], ['sin_condicion', 'Pedidas sin condición'],
  ['autorizadas', 'Autorizadas'], ['entregadas', 'Entregadas'],
  ['diferencia_pedidas_autorizadas', 'Pedidas − autorizadas'],
  ['diferencia_autorizadas_entregadas', 'Autorizadas − entregadas'],
] as const
</script>

<template>
  <SurfacePanel class="min-w-0" aria-labelledby="titulo-indicadores">
    <h2 id="titulo-indicadores">Indicadores del período</h2>
    <p class="nota">Cantidades de comidas. Los almuerzos de residentes generados por Alimentación no tienen condición Regular o Excepción.</p>
    <dl class="mt-6 grid grid-cols-2 gap-x-4 gap-y-6 lg:grid-cols-4">
      <div v-for="[campo, etiqueta] in campos" :key="campo" class="indicador">
        <dt>{{ etiqueta }}</dt>
        <dd class="mt-1 text-2xl font-semibold tabular-nums">{{ datos[campo] }}</dd>
      </div>
    </dl>
  </SurfacePanel>
  <SurfacePanel v-if="datos.grupos.length" class="min-w-0" aria-labelledby="titulo-agrupaciones">
    <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
      <h2 id="titulo-agrupaciones">Totales por {{ agrupamiento.toLocaleLowerCase('es') }}</h2>
      <Button type="button" variant="create" size="touch" :disabled="exportando" aria-label="Exportar CSV: indicadores agrupados" @click="$emit('exportar')">Exportar CSV</Button>
    </div>
    <p class="nota mb-3 lg:hidden">Deslizá la tabla horizontalmente para ver todas las columnas.</p>
    <Table>
      <TableCaption>Cantidad de comidas · Agrupamiento: {{ agrupamiento }}</TableCaption>
      <TableHeader><TableRow>
        <TableHead scope="col" class="min-w-28 whitespace-normal">{{ agrupamiento }}</TableHead>
        <TableHead v-for="[campo, etiqueta] in campos" :key="campo" scope="col" class="min-w-28 whitespace-normal">{{ etiqueta }}</TableHead>
      </TableRow></TableHeader>
      <TableBody><TableRow v-for="fila in datos.grupos" :key="fila.grupo">
        <TableCell class="font-medium">{{ fila.etiqueta }}</TableCell>
        <TableCell v-for="[campo] in campos" :key="campo" class="tabular-nums">{{ fila[campo] }}</TableCell>
      </TableRow></TableBody>
      <TableFooter><TableRow>
        <TableCell>Total del período</TableCell>
        <TableCell v-for="[campo] in campos" :key="campo" class="tabular-nums">{{ datos[campo] }}</TableCell>
      </TableRow></TableFooter>
    </Table>
  </SurfacePanel>
</template>

<style scoped>
h2 { font-size: var(--text-heading-sm); }
.nota, dt { color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.nota { margin: 0; }
.indicador { border-left: 2px solid var(--color-ludovica); padding-left: 12px; }
.indicador dd { margin-left: 0; font-size: var(--text-heading); font-weight: 700; }
</style>
