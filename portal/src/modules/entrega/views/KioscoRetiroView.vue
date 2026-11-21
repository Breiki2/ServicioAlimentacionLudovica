<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeftIcon, CheckIcon, Trash2Icon, UserCheckIcon, UsersIcon } from '@lucide/vue'
import type { ApiError } from '@/api/http'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { useKioscoRetiroStore } from '@/stores/kioscoRetiro'
import {
  ETIQUETA_TURNO,
  formatearErroresConflicto,
  sanearDni,
  sanearNombre,
  validarTerceroResponsable,
  type PersonaBasica,
} from '../kiosco'
import { registrarEntrega } from '../services/entregaService'

const router = useRouter()
const retiroStore = useKioscoRetiroStore()

const tipoResponsable = ref<'grupo' | 'tercero'>('grupo')
const responsableGrupoId = ref<number | null>(
  retiroStore.seleccionadasLista[0]?.persona.id ?? null,
)
const filtroLista = ref('')

const terceroDni = ref('')
const terceroNombre = ref('')
const terceroApellido = ref('')
const erroresTercero = ref<{ dni?: string; nombre?: string; apellido?: string }>({})

const errorEnvio = ref('')
const conflictosEnvio = ref<string[]>([])
const enviando = ref(false)

const fechaVisible = computed(() =>
  retiroStore.fecha.split('-').reverse().join('/'),
)
const etiquetaTurno = computed(() => ETIQUETA_TURNO[retiroStore.turnoCalculado])
const seleccionadas = computed(() => retiroStore.seleccionadasLista)

const resumenMenus = computed(() => {
  const conteo = new Map<string, number>()
  for (const sol of seleccionadas.value) {
    conteo.set(sol.tipo_menu.nombre, (conteo.get(sol.tipo_menu.nombre) ?? 0) + 1)
  }
  return [...conteo.entries()].map(([nombre, cantidad]) => ({ nombre, cantidad }))
})

const resumenSectores = computed(() => {
  const conteo = new Map<string, number>()
  for (const sol of seleccionadas.value) {
    conteo.set(sol.sector.nombre, (conteo.get(sol.sector.nombre) ?? 0) + 1)
  }
  return [...conteo.entries()].map(([nombre, cantidad]) => ({ nombre, cantidad }))
})

const solicitudesFiltradas = computed(() => {
  const termino = filtroLista.value.trim().toLowerCase()
  if (!termino) return seleccionadas.value
  return seleccionadas.value.filter((sol) => {
    const nombreCompleto = `${sol.persona.apellido} ${sol.persona.nombre}`.toLowerCase()
    const sector = sol.sector.nombre.toLowerCase()
    return (
      nombreCompleto.includes(termino) ||
      String(sol.persona.dni).includes(termino) ||
      sector.includes(termino)
    )
  })
})

const responsableActual = computed(
  () => seleccionadas.value.find((sol) => sol.persona.id === responsableGrupoId.value) ?? null,
)

watch(
  seleccionadas,
  (lista) => {
    if (!lista.length && !enviando.value) {
      void router.replace({ name: 'kiosco' })
      return
    }
    if (
      responsableGrupoId.value === null ||
      !lista.some((sol) => sol.persona.id === responsableGrupoId.value)
    ) {
      responsableGrupoId.value = lista[0]?.persona.id ?? null
    }
  },
  { flush: 'post' },
)

onMounted(() => {
  if (!seleccionadas.value.length) {
    void router.replace({ name: 'kiosco' })
  }
})

function volverASeleccion(): void {
  if (enviando.value) return
  void router.push({ name: 'kiosco' })
}

function quitarPersona(personaId: number): void {
  if (enviando.value) return
  retiroStore.quitarPersona(personaId)
}

function seleccionarResponsable(personaId: number): void {
  if (enviando.value) return
  tipoResponsable.value = 'grupo'
  responsableGrupoId.value = personaId
}

function escribirTerceroDni(evento: Event): void {
  const campo = evento.target as HTMLInputElement
  const limpio = sanearDni(campo.value)
  if (campo.value !== limpio) campo.value = limpio
  terceroDni.value = limpio
}

function escribirTerceroNombre(evento: Event): void {
  const campo = evento.target as HTMLInputElement
  const limpio = sanearNombre(campo.value)
  if (campo.value !== limpio) campo.value = limpio
  terceroNombre.value = limpio
}

function escribirTerceroApellido(evento: Event): void {
  const campo = evento.target as HTMLInputElement
  const limpio = sanearNombre(campo.value)
  if (campo.value !== limpio) campo.value = limpio
  terceroApellido.value = limpio
}

async function confirmarEntrega(): Promise<void> {
  if (enviando.value || !seleccionadas.value.length) return

  errorEnvio.value = ''
  conflictosEnvio.value = []
  erroresTercero.value = {}

  let responsablePayload:
    | { personal_id: number }
    | { dni: string; nombre: string; apellido: string }

  if (seleccionadas.value.length === 1) {
    responsablePayload = { personal_id: seleccionadas.value[0]!.persona.id }
  } else if (tipoResponsable.value === 'grupo') {
    if (!responsableGrupoId.value) {
      errorEnvio.value = 'Seleccioná una persona del grupo como responsable del retiro.'
      return
    }
    responsablePayload = { personal_id: responsableGrupoId.value }
  } else {
    const validacion = validarTerceroResponsable({
      dni: terceroDni.value,
      nombre: terceroNombre.value,
      apellido: terceroApellido.value,
    })
    if (!validacion.valido) {
      erroresTercero.value = validacion.errores
      return
    }
    responsablePayload = {
      dni: terceroDni.value.trim(),
      nombre: terceroNombre.value.trim(),
      apellido: terceroApellido.value.trim(),
    }
  }

  const cuerpo = {
    personas: seleccionadas.value.map((sol) => ({
      personal_id: sol.persona.id,
      comidas: [sol.tipo_comida.id],
    })),
    responsable: responsablePayload,
  }

  const cantidadRetirada = seleccionadas.value.length
  const turnoLabel = etiquetaTurno.value
  const personasPorId = new Map<number, PersonaBasica>(
    seleccionadas.value.map((sol) => [sol.persona.id, sol.persona]),
  )

  enviando.value = true
  try {
    await registrarEntrega(cuerpo)
    retiroStore.limpiarSeleccion()
    retiroStore.registrarConfirmacion(
      `Entrega registrada correctamente: ${cantidadRetirada} persona${cantidadRetirada === 1 ? '' : 's'} · ${turnoLabel}.`,
    )
    await router.push({ name: 'kiosco' })
  } catch (errorApi) {
    const api = errorApi as ApiError
    if (api.status === 409) {
      const lista = formatearErroresConflicto(
        api.errores,
        personasPorId,
        retiroStore.nombresComidaPorId,
      )
      conflictosEnvio.value = lista.length
        ? lista
        : ['Al menos una comida seleccionada ya fue entregada.']
      errorEnvio.value =
        'Se quitaron del retiro las personas que ya tenían entrega registrada.'

      const idsConConflicto: number[] = []
      for (const clave of Object.keys(api.errores ?? {})) {
        const match = /^persona_(\d+)_comida_\d+$/.exec(clave)
        if (match) idsConConflicto.push(Number(match[1]))
      }
      retiroStore.quitarPersonasPorIds(idsConConflicto)
    } else if (api.status === 400) {
      const err = api.errores ?? {}
      const nuevosErrores: { dni?: string; nombre?: string; apellido?: string } = {}
      if (typeof err['responsable.dni'] === 'string') nuevosErrores.dni = err['responsable.dni']
      if (typeof err['responsable.nombre'] === 'string') {
        nuevosErrores.nombre = err['responsable.nombre']
      }
      if (typeof err['responsable.apellido'] === 'string') {
        nuevosErrores.apellido = err['responsable.apellido']
      }
      erroresTercero.value = nuevosErrores
      errorEnvio.value = api.mensaje || 'Revisá los datos del responsable.'
    } else {
      errorEnvio.value = api.mensaje || 'No se pudo registrar la entrega. Intentá nuevamente.'
    }
  } finally {
    enviando.value = false
  }
}
</script>

<template>
  <section
    class="mx-auto grid w-full max-w-[1440px] gap-4 pt-2 pb-8 max-[767px]:pt-14"
    aria-labelledby="titulo-confirmar-retiro"
  >
    <header class="flex flex-wrap items-center justify-between gap-3 min-[768px]:pr-[340px]">
      <div class="flex flex-wrap items-center gap-3">
        <Button
          type="button"
          variant="outline"
          size="touch"
          class="min-w-12 touch-manipulation border-[1.5px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] shadow-xs hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)]     "
          :disabled="enviando"
          @click="volverASeleccion"
        >
          <ArrowLeftIcon aria-hidden="true" />
          <span>Volver a la selección</span>
        </Button>

        <div>
          <p class="m-0 text-[length:var(--text-body-sm)] font-medium text-[var(--color-tinta)] opacity-80">
            {{ fechaVisible }} · {{ etiquetaTurno }}
          </p>
          <h1
            id="titulo-confirmar-retiro"
            class="m-0 text-[length:var(--text-heading-md)] leading-tight text-[var(--color-bosque)]"
          >
            Confirmar retiro ({{ seleccionadas.length }})
          </h1>
        </div>
      </div>
    </header>

    <div class="grid items-start gap-4 min-[960px]:grid-cols-[minmax(0,1.15fr)_minmax(360px,1fr)]">
      <section
        class="grid gap-4 rounded-[var(--radius-cards)] border border-[var(--color-plata)] bg-[var(--color-hueso)]  p-4 text-[var(--color-tinta)]"
        aria-labelledby="subtitulo-resumen-retiro"
      >
        <div class="grid gap-2">
          <h2
            id="subtitulo-resumen-retiro"
            class="m-0 flex items-center gap-2 text-[length:var(--text-subheading)] text-[var(--color-bosque)]"
          >
            <UsersIcon class="size-5 shrink-0" aria-hidden="true" />
            <span>Resumen del retiro</span>
          </h2>

          <div class="flex flex-wrap gap-2">
            <span
              v-for="item in resumenMenus"
              :key="item.nombre"
              class="rounded-[var(--radius-pills)] border border-[var(--color-salvia)]/60 bg-[var(--color-niebla-menta)] px-3 py-1 text-[length:var(--text-body-sm)] font-bold text-[var(--color-bosque)] tabular-nums"
            >
              {{ item.nombre }}: {{ item.cantidad }}
            </span>
          </div>

          <p
            v-if="resumenSectores.length > 1"
            class="m-0 text-[length:var(--text-body-sm)] text-[var(--color-musgo-gris)]"
          >
            Sectores:
            {{ resumenSectores.map((s) => `${s.nombre} (${s.cantidad})`).join(' · ') }}
          </p>
        </div>

        <Input
          v-if="seleccionadas.length > 1"
          v-model="filtroLista"
          type="search"
          autocomplete="off"
          placeholder="Buscar por apellido, nombre, DNI o sector…"
          aria-label="Buscar persona en el retiro por apellido, nombre, DNI o sector"
          class="min-h-12 border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)]"
          :disabled="enviando"
        />

        <ul
          v-if="solicitudesFiltradas.length"
          class="m-0 grid max-h-[58dvh] list-none gap-2 overflow-y-auto pr-1 p-0"
        >
          <li
            v-for="sol in solicitudesFiltradas"
            :key="sol.persona.id"
            class="flex flex-wrap items-center justify-between gap-2.5 rounded-lg border px-3.5 py-2.5 transition-colors"
            :class="
              seleccionadas.length > 1 &&
              tipoResponsable === 'grupo' &&
              responsableGrupoId === sol.persona.id
                ? 'border-[var(--color-ludovica)] bg-[var(--color-niebla-menta)]'
                : 'border-[var(--color-plata)] bg-[var(--color-brote)]'
            "
          >
            <div class="min-w-0 flex-1">
              <strong class="block text-[length:var(--text-body)] text-[var(--color-bosque)]">
                {{ sol.persona.apellido }}, {{ sol.persona.nombre }}
              </strong>
              <p class="mt-0.5 mb-0 flex flex-wrap items-center gap-1.5 text-[length:var(--text-body-sm)] text-[var(--color-musgo-gris)] tabular-nums">
                <span>DNI {{ sol.persona.dni }}</span>
                <span aria-hidden="true">·</span>
                <span>{{ sol.sector.nombre }}</span>
                <span aria-hidden="true">·</span>
                <span
                  class="rounded-[var(--radius-pills)] bg-[var(--color-niebla-menta)] px-2.5 py-0.5 text-[length:var(--text-caption)] font-bold text-[var(--color-bosque)]"
                >
                  {{ sol.tipo_menu.nombre }}
                </span>
              </p>
            </div>

            <div class="flex flex-wrap items-center gap-2">
              <Button
                v-if="seleccionadas.length > 1"
                type="button"
                :variant="
                  tipoResponsable === 'grupo' && responsableGrupoId === sol.persona.id
                    ? 'blue'
                    : 'outline'
                "
                size="touch"
                class="w-60 touch-manipulation rounded-[var(--radius-pills)] border-[1.5px] font-semibold"
                :class="
                  tipoResponsable === 'grupo' && responsableGrupoId === sol.persona.id
                    ? 'border-[var(--color-ludovica)] bg-[var(--color-ludovica)] text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:border-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]'
                    : 'border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:border-[var(--color-ludovica)] hover:bg-[var(--color-niebla-menta)]'
                "
                :aria-pressed="tipoResponsable === 'grupo' && responsableGrupoId === sol.persona.id"
                :disabled="enviando"
                @click="seleccionarResponsable(sol.persona.id)"
              >
                <UserCheckIcon class="size-4 shrink-0" aria-hidden="true" />
                <span>
                  {{
                    tipoResponsable === 'grupo' && responsableGrupoId === sol.persona.id
                      ? 'Retira pedido'
                      : 'Elegir responsable'
                  }}
                </span>
              </Button>
              <Button
                type="button"
                variant="ghost"
                size="icon"
                class="size-12 shrink-0 text-[var(--color-musgo-gris)] hover:bg-[var(--color-niebla-menta)] hover:text-[var(--color-error)]"
                :disabled="enviando"
                :aria-label="`Quitar a ${sol.persona.apellido}, ${sol.persona.nombre} del retiro`"
                @click="quitarPersona(sol.persona.id)"
              >
                <Trash2Icon class="size-5" aria-hidden="true" />
              </Button>
            </div>
          </li>
        </ul>
        <p
          v-else
          class="m-0 rounded-lg border border-[var(--color-plata)] bg-[var(--color-brote)] px-3.5 py-3 text-[length:var(--text-body-sm)] text-[var(--color-musgo-gris)]"
        >
          No hay coincidencias con «{{ filtroLista }}».
        </p>
      </section>

      <section
        class="grid gap-4 rounded-[var(--radius-cards)] border border-[var(--color-plata)] bg-[var(--color-hueso)]  p-4 text-[var(--color-tinta)] min-[960px]:sticky min-[960px]:top-3"
        aria-labelledby="subtitulo-responsable-retiro"
      >
        <h2
          id="subtitulo-responsable-retiro"
          class="m-0 text-[length:var(--text-subheading)] text-[var(--color-bosque)]"
        >
          Responsable del retiro
        </h2>

        <p
          v-if="seleccionadas.length === 1"
          class="m-0 rounded-lg border border-[var(--color-plata)] bg-[var(--color-brote)] p-3.5"
        >
          Retira personalmente:
          <strong>
            {{ seleccionadas[0]!.persona.apellido }}, {{ seleccionadas[0]!.persona.nombre }}
          </strong>
          (DNI {{ seleccionadas[0]!.persona.dni }})
        </p>

        <template v-else>
          <div
            class="grid grid-cols-2 gap-2 max-[520px]:grid-cols-1"
            role="group"
            aria-label="Tipo de responsable del retiro"
          >
            <Button
              type="button"
              :variant="tipoResponsable === 'grupo' ? 'blue' : 'outline'"
              size="touch"
              class="min-w-12 touch-manipulation rounded-[var(--radius-pills)] font-semibold"
              :class="
                tipoResponsable === 'grupo'
                  ? 'bg-[var(--color-ludovica)] text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]   '
                  : 'border-[var(--color-piedra)] bg-[var(--color-brote)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)]     '
              "
              :aria-pressed="tipoResponsable === 'grupo'"
              :disabled="enviando"
              @click="tipoResponsable = 'grupo'"
            >
              Persona incluida en la selección
            </Button>
            <Button
              type="button"
              :variant="tipoResponsable === 'tercero' ? 'blue' : 'outline'"
              size="touch"
              class="min-w-12 touch-manipulation rounded-[var(--radius-pills)] font-semibold"
              :class="
                tipoResponsable === 'tercero'
                  ? 'bg-[var(--color-ludovica)] text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]   '
                  : 'border-[var(--color-piedra)] bg-[var(--color-brote)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)]     '
              "
              :aria-pressed="tipoResponsable === 'tercero'"
              :disabled="enviando"
              @click="tipoResponsable = 'tercero'"
            >
              Otro
            </Button>
          </div>

          <div
            v-if="tipoResponsable === 'grupo'"
            class="grid gap-1.5 rounded-lg border border-[var(--color-ludovica)] bg-[var(--color-niebla-menta)] p-3.5"
          >
            <template v-if="responsableActual">
              <p class="m-0 text-[length:var(--text-caption)] font-semibold tracking-wide text-[var(--color-bosque)] uppercase">
                Responsable seleccionado
              </p>
              <strong class="text-[length:var(--text-body)] text-[var(--color-bosque)]">
                {{ responsableActual.persona.apellido }}, {{ responsableActual.persona.nombre }}
              </strong>
              <p class="m-0 text-[length:var(--text-body-sm)] text-[var(--color-musgo-gris)] tabular-nums">
                DNI {{ responsableActual.persona.dni }} · {{ responsableActual.sector.nombre }}
              </p>
            </template>
            <p class="mt-1 mb-0 text-[length:var(--text-caption)] text-[var(--color-musgo-gris)]">
              Podés cambiar quién retira desde el listado de solicitudes.
            </p>
          </div>

          <div v-else class="grid gap-3">
            <div class="grid gap-2">
              <Label for="tercero-dni">DNI del responsable</Label>
              <Input
                id="tercero-dni"
                v-model="terceroDni"
                type="text"
                inputmode="numeric"
                maxlength="9"
                placeholder="Entre 7 y 9 dígitos"
                class="min-h-[52px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[length:var(--text-subheading)] md:text-[length:var(--text-subheading)] text-[var(--color-tinta)]   "
                :disabled="enviando"
                :aria-invalid="!!erroresTercero.dni"
                :aria-describedby="erroresTercero.dni ? 'error-tercero-dni' : undefined"
                @input="escribirTerceroDni"
              />
              <p
                v-if="erroresTercero.dni"
                id="error-tercero-dni"
                class="m-0 text-[length:var(--text-body-sm)] font-semibold text-[var(--color-error)]"
                role="alert"
              >
                {{ erroresTercero.dni }}
              </p>
            </div>
            <div class="grid gap-2">
              <Label for="tercero-nombre">Nombre del responsable</Label>
              <Input
                id="tercero-nombre"
                v-model="terceroNombre"
                type="text"
                maxlength="50"
                class="min-h-[52px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[length:var(--text-subheading)] md:text-[length:var(--text-subheading)] text-[var(--color-tinta)]   "
                :disabled="enviando"
                :aria-invalid="!!erroresTercero.nombre"
                :aria-describedby="erroresTercero.nombre ? 'error-tercero-nombre' : undefined"
                @input="escribirTerceroNombre"
              />
              <p
                v-if="erroresTercero.nombre"
                id="error-tercero-nombre"
                class="m-0 text-[length:var(--text-body-sm)] font-semibold text-[var(--color-error)]"
                role="alert"
              >
                {{ erroresTercero.nombre }}
              </p>
            </div>
            <div class="grid gap-2">
              <Label for="tercero-apellido">Apellido del responsable</Label>
              <Input
                id="tercero-apellido"
                v-model="terceroApellido"
                type="text"
                maxlength="50"
                class="min-h-[52px] border-[var(--color-piedra)] bg-[var(--color-input)] text-[length:var(--text-subheading)] md:text-[length:var(--text-subheading)] text-[var(--color-tinta)]   "
                :disabled="enviando"
                :aria-invalid="!!erroresTercero.apellido"
                :aria-describedby="erroresTercero.apellido ? 'error-tercero-apellido' : undefined"
                @input="escribirTerceroApellido"
              />
              <p
                v-if="erroresTercero.apellido"
                id="error-tercero-apellido"
                class="m-0 text-[length:var(--text-body-sm)] font-semibold text-[var(--color-error)]"
                role="alert"
              >
                {{ erroresTercero.apellido }}
              </p>
            </div>
          </div>
        </template>

        <div
          v-if="errorEnvio || conflictosEnvio.length"
          class="grid gap-1.5 rounded-lg border border-[var(--color-error)] px-3.5 py-3 text-[var(--color-error)]"
          role="alert"
        >
          <p v-if="errorEnvio" class="m-0 font-semibold">{{ errorEnvio }}</p>
          <ul v-if="conflictosEnvio.length" class="m-0 pl-5">
            <li v-for="conflicto in conflictosEnvio" :key="conflicto">{{ conflicto }}</li>
          </ul>
        </div>

        <div class="flex flex-wrap gap-2.5 border-t border-[var(--color-plata)] pt-3">
          <Button
            type="button"
            variant="outline"
            size="touch"
            class="min-w-12 flex-1 touch-manipulation border-[var(--color-piedra)] bg-[var(--color-input)] text-[var(--color-tinta)] hover:bg-[var(--color-niebla-menta)]     "
            :disabled="enviando"
            @click="volverASeleccion"
          >
            Volver
          </Button>
          <Button
            type="button"
            variant="blue"
            size="touch"
            class="min-w-12 flex-[2] touch-manipulation rounded-[var(--radius-buttons)] bg-[var(--color-ludovica)] font-bold text-[var(--color-hueso)] hover:bg-[var(--color-bosque)] dark:bg-[var(--color-menta)] dark:text-[var(--color-pino)] dark:hover:bg-[var(--color-menta-hover)]   "
            :disabled="enviando || !seleccionadas.length"
            @click="confirmarEntrega"
          >
            <CheckIcon aria-hidden="true" />
            <span>
              {{
                enviando
                  ? 'Registrando…'
                  : `Confirmar entrega (${seleccionadas.length})`
              }}
            </span>
          </Button>
        </div>
      </section>
    </div>
  </section>
</template>
