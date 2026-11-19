import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import {
  fechaLocalISO,
  type SolicitudAutorizada,
  type TurnoClave,
} from '@/modules/entrega/kiosco'

const CLAVE_STORAGE = 'ludovica_kiosco_retiro'

interface EstadoPersistido {
  fecha: string
  turnoCalculado: TurnoClave
  seleccionadas: SolicitudAutorizada[]
  nombresComida: Array<[number, string]>
}

function leerEstadoInicial(): EstadoPersistido | null {
  try {
    const bruto = sessionStorage.getItem(CLAVE_STORAGE)
    if (!bruto) return null
    const parsed = JSON.parse(bruto) as Partial<EstadoPersistido>
    if (!parsed.fecha || !parsed.turnoCalculado || !Array.isArray(parsed.seleccionadas)) {
      return null
    }
    if (parsed.fecha !== fechaLocalISO()) return null
    return {
      fecha: parsed.fecha,
      turnoCalculado: parsed.turnoCalculado,
      seleccionadas: parsed.seleccionadas,
      nombresComida: Array.isArray(parsed.nombresComida) ? parsed.nombresComida : [],
    }
  } catch {
    return null
  }
}

export const useKioscoRetiroStore = defineStore('kioscoRetiro', () => {
  const inicial = leerEstadoInicial()

  const fecha = ref(inicial?.fecha ?? fechaLocalISO())
  const turnoCalculado = ref<TurnoClave>(inicial?.turnoCalculado ?? 'desayuno')
  const seleccionadas = ref<Map<number, SolicitudAutorizada>>(
    new Map((inicial?.seleccionadas ?? []).map((sol) => [sol.persona.id, sol])),
  )
  const nombresComidaPorId = ref<Map<number, string>>(
    new Map(inicial?.nombresComida ?? []),
  )
  const confirmacionExito = ref('')

  const seleccionadasLista = computed(() => [...seleccionadas.value.values()])

  function persistir(): void {
    try {
      if (seleccionadas.value.size === 0) {
        sessionStorage.removeItem(CLAVE_STORAGE)
        return
      }
      const payload: EstadoPersistido = {
        fecha: fecha.value,
        turnoCalculado: turnoCalculado.value,
        seleccionadas: [...seleccionadas.value.values()],
        nombresComida: [...nombresComidaPorId.value.entries()],
      }
      sessionStorage.setItem(CLAVE_STORAGE, JSON.stringify(payload))
    } catch {
      // Sin almacenamiento disponible: el estado sigue funcionando en memoria.
    }
  }

  function setContextoTurno(
    nuevaFecha: string,
    nuevoTurno: TurnoClave,
    mapaNombresComida?: Map<number, string>,
  ): void {
    const cambioContexto =
      fecha.value !== nuevaFecha || turnoCalculado.value !== nuevoTurno
    fecha.value = nuevaFecha
    turnoCalculado.value = nuevoTurno
    if (mapaNombresComida && mapaNombresComida.size > 0) {
      nombresComidaPorId.value = new Map(mapaNombresComida)
    }
    if (cambioContexto && seleccionadas.value.size > 0) {
      seleccionadas.value = new Map()
    }
    persistir()
  }

  function alternarPersona(solicitud: SolicitudAutorizada): void {
    const copia = new Map(seleccionadas.value)
    if (copia.has(solicitud.persona.id)) {
      copia.delete(solicitud.persona.id)
    } else {
      copia.set(solicitud.persona.id, solicitud)
    }
    seleccionadas.value = copia
    persistir()
  }

  function reemplazarMapa(nuevoMapa: Map<number, SolicitudAutorizada>): void {
    seleccionadas.value = new Map(nuevoMapa)
    persistir()
  }

  function quitarPersona(personaId: number): void {
    if (!seleccionadas.value.has(personaId)) return
    const copia = new Map(seleccionadas.value)
    copia.delete(personaId)
    seleccionadas.value = copia
    persistir()
  }

  function quitarPersonasPorIds(ids: Iterable<number>): void {
    const copia = new Map(seleccionadas.value)
    let cambio = false
    for (const id of ids) {
      if (copia.delete(id)) cambio = true
    }
    if (cambio) {
      seleccionadas.value = copia
      persistir()
    }
  }

  function limpiarSeleccion(): void {
    seleccionadas.value = new Map()
    persistir()
  }

  function registrarConfirmacion(mensaje: string): void {
    confirmacionExito.value = mensaje
  }

  function consumirConfirmacion(): string {
    const msg = confirmacionExito.value
    confirmacionExito.value = ''
    return msg
  }

  return {
    fecha,
    turnoCalculado,
    seleccionadas,
    seleccionadasLista,
    nombresComidaPorId,
    confirmacionExito,
    setContextoTurno,
    alternarPersona,
    reemplazarMapa,
    quitarPersona,
    quitarPersonasPorIds,
    limpiarSeleccion,
    registrarConfirmacion,
    consumirConfirmacion,
  }
})
