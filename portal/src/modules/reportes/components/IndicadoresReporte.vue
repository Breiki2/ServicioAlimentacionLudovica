<script setup lang="ts">
import { Button } from '@/components/ui/button'
import SurfacePanel from '@/components/SurfacePanel.vue'
import { Table, TableBody, TableCaption, TableCell, TableFooter, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import type { ResumenIndicadores } from '../datosGraficos'

defineProps<{ datos: ResumenIndicadores | null; agrupamiento: string; exportando: boolean; seccion: 'resumen' | 'agrupaciones' }>()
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
  <SurfacePanel v-if="seccion === 'resumen'" as="div" class="min-w-0">
    <h2 id="titulo-indicadores">Indicadores del período</h2>
    <p v-if="datos" class="nota">Cantidades de comidas. Los almuerzos de residentes generados por Alimentación no tienen condición Regular o Excepción.</p>
    <dl v-if="datos" class="grid grid-cols-2 gap-x-4 gap-y-6 lg:grid-cols-4">
      <div v-for="[campo, etiqueta] in campos" :key="campo" class="indicador">
        <dt>{{ etiqueta }}</dt>
        <dd class="mt-1 text-2xl font-semibold tabular-nums">{{ datos[campo] }}</dd>
      </div>
    </dl>
  </SurfacePanel>
  <SurfacePanel v-if="seccion === 'agrupaciones'" class="min-w-0" aria-labelledby="titulo-agrupaciones">
    <slot />
    <details v-if="datos?.grupos.length">
      <summary class="cursor-pointer py-3">
        <h3 id="titulo-agrupaciones" class="inline">Totales por {{ agrupamiento.toLocaleLowerCase('es') }}</h3>
      </summary>
      <div class="mt-4 grid min-w-0 gap-4">
        <Button type="button" variant="create" size="touch" class="justify-self-start" :disabled="exportando" aria-label="Exportar CSV: indicadores agrupados" @click="$emit('exportar')">Exportar CSV</Button>
        <p class="nota lg:hidden">Deslizá la tabla horizontalmente para ver todas las columnas.</p>
        <Table>
          <TableCaption>Cantidad de comidas - Agrupamiento: {{ agrupamiento }}</TableCaption>
          <TableHeader><TableRow>
            <TableHead scope="col" class="min-w-28 whitespace-normal">{{ agrupamiento }}</TableHead>
            <TableHead v-for="[campo, etiqueta] in campos" :key="campo" scope="col" class="min-w-28 whitespace-normal">{{ etiqueta }}</TableHead>
          </TableRow></TableHeader>
          <TableBody><TableRow v-for="fila in datos.grupos" :key="JSON.stringify(fila.grupo)">
            <TableCell class="font-medium whitespace-normal">{{ fila.etiqueta }}</TableCell>
            <TableCell v-for="[campo] in campos" :key="campo" class="tabular-nums">{{ fila[campo] }}</TableCell>
          </TableRow></TableBody>
          <TableFooter><TableRow>
            <TableCell>Total del período</TableCell>
            <TableCell v-for="[campo] in campos" :key="campo" class="tabular-nums">{{ datos[campo] }}</TableCell>
          </TableRow></TableFooter>
        </Table>
      </div>
    </details>
  </SurfacePanel>
</template>

<style scoped>
h2 { font-size: var(--text-heading-sm); }
h3 { font-size: var(--text-subheading); }
.nota, dt { color: var(--color-musgo-gris); font-size: var(--text-body-sm); }
.nota { margin: 0; }
.indicador { border-left: 2px solid var(--color-ludovica); padding-left: 12px; }
.indicador dd { margin-left: 0; font-size: var(--text-heading); font-weight: 700; }
</style>
