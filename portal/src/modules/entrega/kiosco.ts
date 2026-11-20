export const ORDEN_TURNOS = ['desayuno', 'almuerzo', 'merienda', 'cena'] as const

export type TurnoClave = (typeof ORDEN_TURNOS)[number]

export interface HorarioTurno {
  inicio: string
  fin: string
}

export type HorariosComida = Record<TurnoClave, HorarioTurno>

export interface Opcion {
  id: number
  nombre: string
}

export interface PersonaBasica {
  id: number
  dni: number
  nombre: string
  apellido: string
}

export interface SolicitudAutorizada {
  solicitud_id: number
  pedido_id: number
  fecha: string
  sector: Opcion
  tipo_comida: Opcion
  tipo_menu: Opcion
  persona: PersonaBasica
  autorizada?: boolean
  entregada: boolean
  fecha_entrega: string | null
}

export const ETIQUETA_TURNO: Record<TurnoClave, string> = {
  desayuno: 'Desayuno',
  almuerzo: 'Almuerzo',
  merienda: 'Merienda',
  cena: 'Cena',
}

export const HORARIOS_POR_DEFECTO: HorariosComida = {
  desayuno: { inicio: '06:00', fin: '11:00' },
  almuerzo: { inicio: '11:00', fin: '15:00' },
  merienda: { inicio: '15:00', fin: '19:00' },
  cena: { inicio: '19:00', fin: '06:00' },
}

function aMinutos(hhmm: string): number {
  const [horas = '0', minutos = '0'] = hhmm.split(':')
  const h = Number(horas)
  const m = Number(minutos)
  if (!Number.isFinite(h) || !Number.isFinite(m)) return 0
  return h * 60 + m
}

export function horaActualHHMM(fecha = new Date()): string {
  const hh = String(fecha.getHours()).padStart(2, '0')
  const mm = String(fecha.getMinutes()).padStart(2, '0')
  return `${hh}:${mm}`
}

export function fechaLocalISO(fecha = new Date()): string {
  const yyyy = fecha.getFullYear()
  const mm = String(fecha.getMonth() + 1).padStart(2, '0')
  const dd = String(fecha.getDate()).padStart(2, '0')
  return `${yyyy}-${mm}-${dd}`
}

/**
 * Devuelve la fecha operativa (`YYYY-MM-DD`) de la jornada del servicio.
 * La jornada cambia al día siguiente al finalizar la Cena y comenzar el
 * Desayuno (`horarios.desayuno.inicio`, por defecto `06:00`).
 */
export function fechaServicioISO(
  horarios: HorariosComida | null | undefined,
  ahora = new Date(),
): string {
  const vigentes = horarios ?? HORARIOS_POR_DEFECTO
  const inicioJornada = aMinutos(vigentes.desayuno.inicio)
  const actual = ahora.getHours() * 60 + ahora.getMinutes()
  if (actual < inicioJornada) {
    const ayer = new Date(ahora)
    ayer.setDate(ayer.getDate() - 1)
    return fechaLocalISO(ayer)
  }
  return fechaLocalISO(ahora)
}

/**
 * Determina el turno vigente según la hora actual y los horarios configurados.
 * Soporta rangos que cruzan la medianoche (ej. cena 19:00–06:00) y, como
 * resguardo ante configuraciones previas con huecos, conserva el turno anterior.
 */
export function calcularTurnoPorHora(
  horarios: HorariosComida | null | undefined,
  horaHHMM = horaActualHHMM(),
): TurnoClave {
  const vigentes = horarios ?? HORARIOS_POR_DEFECTO
  const actual = aMinutos(horaHHMM)

  for (const turno of ORDEN_TURNOS) {
    const rango = vigentes[turno] ?? HORARIOS_POR_DEFECTO[turno]
    const inicio = aMinutos(rango.inicio)
    const fin = aMinutos(rango.fin)
    if (inicio < fin && actual >= inicio && actual < fin) return turno
    if (inicio > fin && (actual >= inicio || actual < fin)) return turno
  }

  let anterior: TurnoClave = 'cena'
  for (const turno of ORDEN_TURNOS) {
    const rango = vigentes[turno] ?? HORARIOS_POR_DEFECTO[turno]
    if (aMinutos(rango.inicio) <= actual) {
      anterior = turno
    }
  }
  return anterior
}

/** Deja solo dígitos: el DNI del kiosco no admite espacios ni otros caracteres. */
export function sanearDni(valor: string): string {
  return valor.replace(/\D/g, '')
}

/** Deja letras (con acentos) y espacios simples: sin números, emojis ni símbolos. */
export function sanearNombre(valor: string): string {
  return valor.replace(/[^\p{L}\s]/gu, '').replace(/\s+/g, ' ')
}

/** Deja letras, dígitos y espacios simples: búsquedas por nombre o DNI. */
export function sanearBusqueda(valor: string): string {
  return valor.replace(/[^\p{L}\p{N}\s]/gu, '').replace(/\s+/g, ' ')
}

/**
 * Valida el DNI en el kiosco: solo dígitos, sin cero inicial y entre 7 y 9 dígitos.
 * Con `alBuscar = false` valida mientras se escribe sin marcar incompleto.
 */
export function validarDniKiosco(dni: string, alBuscar = false): string {
  const limpio = dni.trim()
  if (!limpio) {
    return alBuscar ? 'Ingresá un DNI de 7 a 9 dígitos para buscar.' : ''
  }
  if (!/^\d+$/.test(limpio)) {
    return 'El DNI solo debe contener números.'
  }
  if (limpio.startsWith('0')) {
    return 'El DNI no puede comenzar con cero.'
  }
  if (limpio.length > 9) {
    return 'El DNI no puede superar los 9 dígitos.'
  }
  if (alBuscar && limpio.length < 7) {
    return 'El DNI está incompleto: ingresá entre 7 y 9 dígitos.'
  }
  return ''
}

export function validarTerceroResponsable(datos: {
  dni: string
  nombre: string
  apellido: string
}): { valido: boolean; errores: { dni?: string; nombre?: string; apellido?: string } } {
  const errores: { dni?: string; nombre?: string; apellido?: string } = {}
  const errorDni = validarDniKiosco(datos.dni, true)
  if (errorDni) errores.dni = errorDni

  const nombre = datos.nombre.trim()
  if (!nombre) {
    errores.nombre = 'El nombre del responsable es obligatorio.'
  } else if (nombre.length > 50) {
    errores.nombre = 'El nombre no puede superar los 50 caracteres.'
  }

  const apellido = datos.apellido.trim()
  if (!apellido) {
    errores.apellido = 'El apellido del responsable es obligatorio.'
  } else if (apellido.length > 50) {
    errores.apellido = 'El apellido no puede superar los 50 caracteres.'
  }

  return { valido: Object.keys(errores).length === 0, errores }
}

export function normalizarClaveComida(nombre: string): TurnoClave | null {
  const clave = nombre.trim().toLowerCase()
  if (clave === 'desayuno' || clave === 'almuerzo' || clave === 'merienda' || clave === 'cena') {
    return clave
  }
  return null
}

export function formatearErroresConflicto(
  errores: Record<string, unknown> | null,
  personasPorId: Map<number, PersonaBasica>,
  nombresComidaPorId: Map<number, string>,
): string[] {
  if (!errores) return []
  const mensajes: string[] = []
  for (const [clave, detalle] of Object.entries(errores)) {
    const texto = typeof detalle === 'string' ? detalle : 'La comida ya fue entregada.'
    const coincidencia = /^persona_(\d+)_comida_(\d+)$/.exec(clave)
    if (!coincidencia) {
      mensajes.push(texto)
      continue
    }
    const personaId = Number(coincidencia[1])
    const comidaId = Number(coincidencia[2])
    const persona = personasPorId.get(personaId)
    const comida = nombresComidaPorId.get(comidaId) ?? 'Comida'
    if (persona) {
      mensajes.push(`${persona.apellido}, ${persona.nombre} (DNI ${persona.dni}) — ${comida}: ${texto}`)
    } else {
      mensajes.push(`${comida}: ${texto}`)
    }
  }
  return mensajes
}
