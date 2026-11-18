<script setup lang="ts">
import { DeleteIcon, RotateCcwIcon, SearchIcon } from '@lucide/vue'
import { Button } from '@/components/ui/button'

const props = withDefaults(
  defineProps<{
    modelValue: string
    deshabilitado?: boolean
  }>(),
  { deshabilitado: false },
)

const emit = defineEmits<{
  'update:modelValue': [valor: string]
  buscar: []
  limpiar: []
}>()

const FILAS_DIGITOS = [
  ['1', '2', '3'],
  ['4', '5', '6'],
  ['7', '8', '9'],
] as const

function pulsarDigito(digito: string): void {
  if (props.deshabilitado) return
  const soloDigitos = props.modelValue.replace(/\D/g, '')
  if (soloDigitos.length >= 9) return
  emit('update:modelValue', `${soloDigitos}${digito}`)
}

function borrarUltimo(): void {
  if (props.deshabilitado || !props.modelValue) return
  emit('update:modelValue', props.modelValue.slice(0, -1))
}

function limpiarCampo(): void {
  if (props.deshabilitado) return
  emit('update:modelValue', '')
  emit('limpiar')
}

function buscarPorDni(): void {
  if (props.deshabilitado) return
  emit('buscar')
}
</script>

<template>
  <div class="grid w-full gap-2" role="group" aria-label="Teclado numérico de DNI">
    <div class="grid grid-cols-3 gap-2">
      <template v-for="(fila, indice) in FILAS_DIGITOS" :key="indice">
        <Button
          v-for="digito in fila"
          :key="digito"
          type="button"
          variant="outline"
          size="touch"
          class="min-h-12 min-w-12 touch-manipulation rounded-[var(--radius-cards)] border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[1.25rem] font-bold text-[var(--color-tinta)] shadow-xs tabular-nums hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
          :disabled="deshabilitado"
          :aria-label="`Dígito ${digito}`"
          @click="pulsarDigito(digito)"
        >
          {{ digito }}
        </Button>
      </template>

      <Button
        type="button"
        variant="secondary"
        size="touch"
        class="min-h-12 min-w-12 touch-manipulation gap-1.5 rounded-[var(--radius-cards)] border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-rocio)] text-[length:var(--text-body-sm)] font-semibold text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#4b7d77] dark:bg-[#1c3330] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#264541]"
        :disabled="deshabilitado"
        aria-label="Limpiar DNI"
        @click="limpiarCampo"
      >
        <RotateCcwIcon aria-hidden="true" />
        <span>Limpiar</span>
      </Button>

      <Button
        type="button"
        variant="outline"
        size="touch"
        class="min-h-12 min-w-12 touch-manipulation rounded-[var(--radius-cards)] border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[1.25rem] font-bold text-[var(--color-tinta)] shadow-xs tabular-nums hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#588f88] dark:bg-[#233f3b] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#2d504b]"
        :disabled="deshabilitado"
        aria-label="Dígito 0"
        @click="pulsarDigito('0')"
      >
        0
      </Button>

      <Button
        type="button"
        variant="secondary"
        size="touch"
        class="min-h-12 min-w-12 touch-manipulation gap-1.5 rounded-[var(--radius-cards)] border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-rocio)] text-[length:var(--text-body-sm)] font-semibold text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)] dark:border-[#4b7d77] dark:bg-[#1c3330] dark:text-[var(--color-tinta)] dark:hover:border-[var(--color-menta)] dark:hover:bg-[#264541]"
        :disabled="deshabilitado"
        aria-label="Borrar último dígito"
        @click="borrarUltimo"
      >
        <DeleteIcon aria-hidden="true" />
        <span>Borrar</span>
      </Button>
    </div>

    <Button
      type="button"
      variant="blue"
      size="touch"
      class="min-h-12 min-w-12 w-full touch-manipulation rounded-[var(--radius-buttons)] bg-[var(--color-ludovica)] text-[length:var(--text-subheading)] font-bold text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]"
      :disabled="deshabilitado"
      aria-label="Buscar por DNI"
      @click="buscarPorDni"
    >
      <SearchIcon aria-hidden="true" />
      <span>Buscar</span>
    </Button>
  </div>
</template>
