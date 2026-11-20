<script setup lang="ts">
import { ref } from 'vue'
import { parseDate, type DateValue } from '@internationalized/date'
import { CalendarDaysIcon } from '@lucide/vue'
import { PopoverContent, PopoverPortal, PopoverRoot, PopoverTrigger } from 'reka-ui'
import { Button } from '@/components/ui/button'
import { Calendar } from '@/components/ui/calendar'
import { Label } from '@/components/ui/label'
import { formatearFecha } from '../periodos'

defineProps<{
  id: string
  etiqueta: string
  minimo?: string
  referencia?: string
  errorId?: string
  disabled?: boolean
}>()
const fecha = defineModel<string>({ required: true })
const abierto = ref(false)

function seleccionar(valor: DateValue | undefined) {
  if (!valor) return
  fecha.value = valor.toString()
  abierto.value = false
}
</script>

<template>
  <div class="grid min-w-0 flex-[1_1_180px] gap-2">
    <Label :for="id">{{ etiqueta }}</Label>
    <PopoverRoot v-model:open="abierto">
      <PopoverTrigger as-child>
        <Button
          :id="id" type="button" variant="outline" size="touch"
          class="w-full justify-start border-[var(--color-piedra)] bg-[var(--color-input)]"
          :disabled="disabled" :aria-invalid="!!errorId" :aria-describedby="errorId"
          :aria-label="`${etiqueta}: ${fecha ? formatearFecha(fecha) : 'Elegir fecha'}`"
        >
          <CalendarDaysIcon aria-hidden="true" />
          {{ fecha ? formatearFecha(fecha) : 'Elegir fecha' }}
        </Button>
      </PopoverTrigger>
      <PopoverPortal>
        <PopoverContent
          :aria-label="`Calendario: ${etiqueta}`" align="start" :side-offset="6" :collision-padding="8"
          class="z-50 rounded-lg border bg-popover p-1 text-popover-foreground shadow-md"
        >
          <Calendar
            :model-value="fecha ? parseDate(fecha) : undefined"
            :default-placeholder="!fecha && referencia ? parseDate(referencia) : undefined"
            :min-value="minimo ? parseDate(minimo) : undefined"
            locale="es-AR" :week-starts-on="1"
            class="[--cell-size:clamp(38px,11vw,48px)] [&_[data-slot=calendar-cell-trigger]]:size-[var(--cell-size)]"
            @update:model-value="seleccionar"
          />
        </PopoverContent>
      </PopoverPortal>
    </PopoverRoot>
  </div>
</template>
