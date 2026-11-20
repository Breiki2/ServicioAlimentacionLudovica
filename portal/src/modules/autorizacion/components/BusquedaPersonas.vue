<script setup lang="ts">
import { useId } from 'vue'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

const id = useId()
const dni = defineModel<string>('dni', { required: true })
const nombre = defineModel<string>('nombre', { required: true })
const apellido = defineModel<string>('apellido', { required: true })

function ingresarDni(evento: Event) {
  const campo = evento.target as HTMLInputElement
  campo.value = campo.value.replace(/[^0-9]/g, '')
  dni.value = campo.value
}
</script>

<template>
  <div class="grid min-w-0 flex-[1_1_135px] gap-2">
    <Label :for="`${id}-dni`">DNI</Label>
    <Input :id="`${id}-dni`" :model-value="dni" type="text" inputmode="numeric" maxlength="8" class="min-h-12" @input="ingresarDni" />
  </div>
  <div class="grid min-w-0 flex-[1_1_135px] gap-2">
    <Label :for="`${id}-nombre`">Nombre</Label>
    <Input :id="`${id}-nombre`" v-model="nombre" maxlength="50" class="min-h-12" />
  </div>
  <div class="grid min-w-0 flex-[1_1_135px] gap-2">
    <Label :for="`${id}-apellido`">Apellido</Label>
    <Input :id="`${id}-apellido`" v-model="apellido" maxlength="50" class="min-h-12" />
  </div>
</template>
