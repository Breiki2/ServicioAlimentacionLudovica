<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from 'vue'
import Chart from 'chart.js/auto'
import { Button } from '@/components/ui/button'
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import type { FilaGrafico } from '../datosGraficos'

const props = defineProps<{ titulo: string; dimension: string; filas: FilaGrafico[]; tipo?: 'bar' | 'line' | 'doughnut'; exportando?: boolean }>()
defineEmits<{ exportar: [] }>()
const series = [['pedidas', 'Pedidas', '#285e61'], ['autorizadas', 'Autorizadas', '#956018'], ['entregadas', 'Entregadas', '#6654a3']] as const
const canvas = ref<HTMLCanvasElement | null>(null)
let grafico: Chart | undefined
watch([canvas, () => props.filas], () => {
  grafico?.destroy()
  if (!canvas.value) return
  grafico = new Chart(canvas.value, {
    type: props.tipo ?? 'bar',
    data: {
      labels: props.tipo === 'doughnut' ? series.map(([, etiqueta]) => etiqueta) : props.filas.map((fila) => fila.etiqueta),
      datasets: props.tipo === 'doughnut' ? [{
        label: 'Comidas',
        data: series.map(([campo]) => props.filas[0]?.[campo] ?? 0),
        backgroundColor: series.map(([, , color]) => color),
        borderWidth: 2,
      }] : series.map(([campo, label, color], indice) => ({
        label, data: props.filas.map((fila) => fila[campo]),
        backgroundColor: color, borderColor: color, borderWidth: 2,
        borderDash: indice === 1 ? [6, 3] : [], pointStyle: indice === 2 ? 'triangle' : 'circle',
      })),
    },
    options: {
      responsive: true, maintainAspectRatio: false, animation: false,
      plugins: { legend: { position: 'bottom', onClick: () => {} } },
      ...(props.tipo === 'doughnut' ? {} : {
        scales: { y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: 'Comidas' } } },
      }),
    },
  })
}, { flush: 'post' })
onBeforeUnmount(() => grafico?.destroy())
</script>

<template>
  <section class="min-w-0 rounded-xl border p-4 sm:p-6" :aria-label="titulo">
    <h2 class="mb-4 text-lg font-semibold">{{ titulo }}</h2>
    <div class="relative h-72 min-w-0"><canvas ref="canvas" role="img" :aria-label="`${titulo}. Valores disponibles en la tabla siguiente.`" /></div>
    <p v-if="tipo === 'doughnut'" class="mt-3 text-sm text-muted-foreground">Totales por etapa: una misma comida puede contarse como pedida, autorizada y entregada.</p>
    <details class="mt-4">
      <summary class="cursor-pointer py-3 font-medium">Ver tabla de datos: {{ titulo.toLocaleLowerCase('es') }}</summary>
      <Table>
        <TableCaption>{{ titulo }} · Cantidad de comidas</TableCaption>
        <TableHeader><TableRow>
          <TableHead scope="col">{{ dimension }}</TableHead>
          <TableHead scope="col">Pedidas</TableHead><TableHead scope="col">Autorizadas</TableHead><TableHead scope="col">Entregadas</TableHead>
        </TableRow></TableHeader>
        <TableBody><TableRow v-for="(fila, indice) in filas" :key="indice">
          <TableCell class="font-medium">{{ fila.etiqueta }}</TableCell>
          <TableCell>{{ fila.pedidas }}</TableCell><TableCell>{{ fila.autorizadas }}</TableCell><TableCell>{{ fila.entregadas }}</TableCell>
        </TableRow></TableBody>
      </Table>
    </details>
    <Button type="button" variant="outline" class="mt-4" :disabled="exportando" :aria-label="`Exportar CSV: ${titulo}`" @click="$emit('exportar')">Exportar CSV</Button>
  </section>
</template>
