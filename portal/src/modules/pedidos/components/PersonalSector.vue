<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import type { ApiError } from '@/api/http'
import CargandoIndicador from '@/components/CargandoIndicador.vue'
import EstadoVacio from '@/components/EstadoVacio.vue'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { buscarPersonal, crearPersonal, eliminarPersonal, listarTiposMenu, listarTiposPersonal, modificarPersonal } from '../services/pedidosService'
import './PersonalSector.css'

interface Opcion { id: number; nombre: string }
interface Persona {
  id: number
  dni: number
  nombre: string
  apellido: string
  activo: boolean
  tipo_personal: Opcion
  tipo_menu: Opcion
  sector: Opcion | null
}
interface Listado {
  personnel: Persona[]
  paginacion: { total: number; pagina: number; total_paginas: number }
}
interface Ficha { dni: string; nombre: string; apellido: string; tipo_menu_id: string }

const personal = ref<Persona[]>([])
const tiposMenu = ref<Opcion[]>([])
const tiposPersonal = ref<Opcion[]>([])
const tipoPersonalFijoId = ref<number | null>(null)
const tipoResidenteId = ref<number | null>(null)
const filtroTipoPersonal = ref('todos')
const busqueda = ref('')
const pagina = ref(1)
const totalPaginas = ref(1)
const total = ref(0)
const cargando = ref(true)
const guardando = ref(false)
const retirandoId = ref<number | null>(null)
const errorCarga = ref('')
const errorCatalogos = ref('')
const errorOperacion = ref('')
const mensaje = ref('')
const errores = ref<Record<string, string>>({})
const formularioAbierto = ref(false)
const editando = ref<Persona | null>(null)
const confirmarRetiroId = ref<number | null>(null)
const ficha = ref<Ficha>(fichaVacia())
const tituloFormulario = computed(() => editando.value ? 'Editar ficha' : 'Agregar personal fijo')
const descripcionVacia = computed(() => filtroTipoPersonal.value === 'todos'
  ? 'No hay personas activas disponibles en este sector.'
  : `No hay personas activas de tipo ${tiposPersonal.value.find((tipo) => String(tipo.id) === filtroTipoPersonal.value)?.nombre ?? 'seleccionado'}.`)
let consulta = 0
let temporizadorBusqueda: ReturnType<typeof setTimeout> | undefined

function fichaVacia(): Ficha {
  return { dni: '', nombre: '', apellido: '', tipo_menu_id: '' }
}

async function cargarCatalogos() {
  errorCatalogos.value = ''
  try {
    const [menus, tipos] = await Promise.all([listarTiposMenu(), listarTiposPersonal()])
    tiposMenu.value = menus.data
    tiposPersonal.value = tipos.data
    const fijo = tiposPersonal.value.find((tipo) => tipo.nombre.trim().toLocaleLowerCase('es') === 'personal fijo')
    const residente = tiposPersonal.value.find((tipo) => tipo.nombre.trim().toLocaleLowerCase('es') === 'residente')
    if (!fijo) throw new Error('No está disponible el tipo de personal fijo.')
    tipoPersonalFijoId.value = fijo.id
    tipoResidenteId.value = residente?.id ?? null
  } catch (error) {
    errorCatalogos.value = error instanceof Error && error.message.startsWith('No está')
      ? error.message
      : 'No se pudieron cargar los tipos de menú. Intentá de nuevo.'
  }
}

async function cargarPersonal(nuevaPagina = pagina.value) {
  clearTimeout(temporizadorBusqueda)
  const actual = ++consulta
  cargando.value = true
  errorCarga.value = ''
  try {
    const termino = busqueda.value.trim()
    const filtroBusqueda = termino
      ? /^\d+$/.test(termino) ? { dni: termino } : { nombre: termino }
      : {}
    const respuesta = await buscarPersonal({
      estado: 'activo',
      tipo_personal_id: filtroTipoPersonal.value === 'todos' ? undefined : Number(filtroTipoPersonal.value),
      ...filtroBusqueda,
      page: nuevaPagina,
    })
    if (actual !== consulta) return
    const datos = respuesta.data as Listado
    if (nuevaPagina > datos.paginacion.total_paginas && datos.paginacion.total_paginas > 0) {
      await cargarPersonal(datos.paginacion.total_paginas)
      return
    }
    personal.value = datos.personnel
    pagina.value = datos.paginacion.pagina
    totalPaginas.value = datos.paginacion.total_paginas
    total.value = datos.paginacion.total
  } catch {
    if (actual === consulta) errorCarga.value = 'No se pudo cargar el personal del sector.'
  } finally {
    if (actual === consulta) cargando.value = false
  }
}

function programarBusqueda() {
  clearTimeout(temporizadorBusqueda)
  temporizadorBusqueda = setTimeout(() => { void cargarPersonal(1) }, 250)
}

function limpiarBusqueda() {
  busqueda.value = ''
  void cargarPersonal(1)
}

function abrirAlta() {
  editando.value = null
  ficha.value = fichaVacia()
  errores.value = {}
  mensaje.value = ''
  errorOperacion.value = ''
  confirmarRetiroId.value = null
  formularioAbierto.value = true
}

function abrirEdicion(persona: Persona) {
  editando.value = persona
  ficha.value = {
    dni: String(persona.dni),
    nombre: persona.nombre,
    apellido: persona.apellido,
    tipo_menu_id: String(persona.tipo_menu.id),
  }
  errores.value = {}
  mensaje.value = ''
  errorOperacion.value = ''
  formularioAbierto.value = true
  confirmarRetiroId.value = null
}

function validarFicha(): Record<string, string> {
  const resultado: Record<string, string> = {}
  const dni = ficha.value.dni.trim()
  if (!/^[1-9]\d{6,7}$/.test(dni)) resultado.dni = 'Ingresá un DNI de 7 u 8 dígitos, sin puntos ni ceros iniciales.'
  if (!ficha.value.nombre.trim()) resultado.nombre = 'El nombre es obligatorio.'
  else if (ficha.value.nombre.trim().length > 50) resultado.nombre = 'El nombre no puede superar los 50 caracteres.'
  if (!ficha.value.apellido.trim()) resultado.apellido = 'El apellido es obligatorio.'
  else if (ficha.value.apellido.trim().length > 50) resultado.apellido = 'El apellido no puede superar los 50 caracteres.'
  if (!ficha.value.tipo_menu_id || !tiposMenu.value.some((tipo) => String(tipo.id) === ficha.value.tipo_menu_id)) {
    resultado.tipo_menu_id = 'Seleccioná un tipo de menú.'
  }
  return resultado
}

function aplicarErrorApi(error: ApiError) {
  for (const [campo, detalle] of Object.entries(error.errores ?? {})) {
    errores.value[campo] = String(detalle)
  }
  if (!Object.keys(errores.value).length) errores.value.general = error.mensaje
}

async function guardarFicha() {
  if (guardando.value) return
  errores.value = validarFicha()
  mensaje.value = ''
  if (Object.keys(errores.value).length) return
  if (!tipoPersonalFijoId.value) {
    errores.value.general = 'No está disponible el tipo de personal fijo.'
    return
  }

  guardando.value = true
  const datos = {
    dni: ficha.value.dni.trim(),
    nombre: ficha.value.nombre.trim(),
    apellido: ficha.value.apellido.trim(),
    estado: true,
    tipo_personal_id: tipoPersonalFijoId.value,
    tipo_menu_id: Number(ficha.value.tipo_menu_id),
    ...(editando.value ? { sector_id: editando.value.sector?.id } : {}),
  }
  try {
    if (editando.value) {
      await modificarPersonal(editando.value.id, datos)
      mensaje.value = 'La ficha se actualizó.'
      await cargarPersonal(pagina.value)
    } else {
      await crearPersonal(datos)
      mensaje.value = 'La persona se agregó al sector.'
      filtroTipoPersonal.value = String(tipoPersonalFijoId.value)
      await cargarPersonal(1)
    }
    formularioAbierto.value = false
    editando.value = null
    ficha.value = fichaVacia()
  } catch (error) {
    const api = error as ApiError
    if (api.status === 400 || api.status === 409) {
      aplicarErrorApi(api)
      if (api.status === 409) await cargarPersonal(pagina.value)
    }
  } finally {
    guardando.value = false
  }
}

function cancelarFormulario() {
  formularioAbierto.value = false
  editando.value = null
  errores.value = {}
}

async function retirar(persona: Persona) {
  if (retirandoId.value !== null) return
  retirandoId.value = persona.id
  errorCarga.value = ''
  errorOperacion.value = ''
  mensaje.value = ''
  try {
    const respuesta = await eliminarPersonal(persona.id)
    mensaje.value = respuesta.data.message || 'La persona dejó de estar disponible para nuevos pedidos.'
    confirmarRetiroId.value = null
    if (editando.value?.id === persona.id) cancelarFormulario()
    await cargarPersonal(pagina.value)
  } catch (error) {
    const api = error as ApiError
    errorOperacion.value = api.mensaje || 'No se pudo retirar a la persona.'
    if (api.status === 404 || api.status === 409) await cargarPersonal(pagina.value)
  } finally {
    retirandoId.value = null
  }
}

async function iniciar() {
  cargando.value = true
  await cargarCatalogos()
  if (tipoPersonalFijoId.value) await cargarPersonal(1)
  else cargando.value = false
}

onMounted(() => { void iniciar() })
onBeforeUnmount(() => clearTimeout(temporizadorBusqueda))
</script>

<template>
  <div class="gestion-personal">
    <div class="personal-header">
      <div>
        <h2>Personal del sector</h2>
        <p class="ayuda">Consultá las personas activas y mantené sus fichas al día.</p>
      </div>
      <Button v-if="!formularioAbierto" variant="create" size="touch" type="button" :disabled="!!errorCatalogos" @click="abrirAlta">
        Agregar personal fijo
      </Button>
    </div>

    <p v-if="mensaje" class="mensaje-exito" role="status">{{ mensaje }}</p>
    <p v-if="errorOperacion" class="error-operacion" role="alert">{{ errorOperacion }}</p>
    <div v-if="errorCatalogos" class="aviso error" role="alert">
      <span>{{ errorCatalogos }}</span>
      <Button variant="blue" size="touch" type="button" @click="iniciar">Reintentar</Button>
    </div>

    <section v-if="formularioAbierto" class="panel formulario-panel" aria-labelledby="titulo-formulario">
      <div>
        <p class="ceja">Ficha de personal fijo</p>
        <h3 id="titulo-formulario">{{ tituloFormulario }}</h3>
        <p class="ayuda">El sector se asigna automáticamente a partir de tu usuario.</p>
      </div>
      <form class="formulario" novalidate @submit.prevent="guardarFicha">
        <div class="campo">
          <Label for="personal-dni">DNI</Label>
          <Input id="personal-dni" v-model="ficha.dni" class="control" inputmode="numeric" autocomplete="off" maxlength="8" :aria-invalid="!!errores.dni" :aria-describedby="errores.dni ? 'error-dni' : undefined" />
          <p v-if="errores.dni" id="error-dni" class="error-campo">{{ errores.dni }}</p>
        </div>
        <div class="campo">
          <Label for="personal-nombre">Nombre</Label>
          <Input id="personal-nombre" v-model="ficha.nombre" class="control" autocomplete="given-name" maxlength="50" :aria-invalid="!!errores.nombre" :aria-describedby="errores.nombre ? 'error-nombre' : undefined" />
          <p v-if="errores.nombre" id="error-nombre" class="error-campo">{{ errores.nombre }}</p>
        </div>
        <div class="campo">
          <Label for="personal-apellido">Apellido</Label>
          <Input id="personal-apellido" v-model="ficha.apellido" class="control" autocomplete="family-name" maxlength="50" :aria-invalid="!!errores.apellido" :aria-describedby="errores.apellido ? 'error-apellido' : undefined" />
          <p v-if="errores.apellido" id="error-apellido" class="error-campo">{{ errores.apellido }}</p>
        </div>
        <div class="campo">
          <Label for="personal-menu">Tipo de menú</Label>
          <Select v-model="ficha.tipo_menu_id">
            <SelectTrigger id="personal-menu" class="control" :aria-invalid="!!errores.tipo_menu_id" :aria-describedby="errores.tipo_menu_id ? 'error-menu' : undefined"><SelectValue placeholder="Seleccioná un menú" /></SelectTrigger>
            <SelectContent><SelectItem v-for="tipo in tiposMenu" :key="tipo.id" :value="String(tipo.id)">{{ tipo.nombre }}</SelectItem></SelectContent>
          </Select>
          <p v-if="errores.tipo_menu_id" id="error-menu" class="error-campo">{{ errores.tipo_menu_id }}</p>
        </div>
        <p v-if="errores.general" class="error-general" role="alert">{{ errores.general }}</p>
        <div class="acciones-formulario">
          <Button variant="blue" size="touch" type="submit" :disabled="guardando || !!errorCatalogos">{{ guardando ? 'Guardando…' : editando ? 'Guardar cambios' : 'Agregar persona' }}</Button>
          <Button variant="red" size="touch" type="button" :disabled="guardando" @click="cancelarFormulario">Cancelar</Button>
        </div>
      </form>
    </section>

    <section class="panel listado" aria-labelledby="titulo-listado">
      <div class="listado-titulo">
        <div>
          <h3 id="titulo-listado">Personal disponible</h3>
          <p v-if="!cargando && !errorCarga && !errorCatalogos" class="ayuda">{{ total }} {{ total === 1 ? 'persona disponible' : 'personas disponibles' }}</p>
        </div>
        <div class="campo busqueda-personal" role="search">
          <Label for="buscar-personal">Buscar por nombre o DNI</Label>
          <div class="busqueda-controles">
            <Input id="buscar-personal" v-model="busqueda" class="control" type="search" placeholder="Nombre o DNI" autocomplete="off" @update:model-value="programarBusqueda" />
            <Button variant="blue" size="touch" class="boton-limpiar" type="button" :disabled="!busqueda" @click="limpiarBusqueda">Limpiar</Button>
          </div>
        </div>
        <div class="campo filtro-tipo">
          <Label for="filtro-tipo-personal">Tipo de personal</Label>
          <Select v-model="filtroTipoPersonal" :disabled="cargando || !!errorCatalogos" @update:model-value="cargarPersonal(1)">
            <SelectTrigger id="filtro-tipo-personal" class="control"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value="todos">Todos</SelectItem>
              <SelectItem v-if="tipoPersonalFijoId" :value="String(tipoPersonalFijoId)">Personal Fijo</SelectItem>
              <SelectItem v-if="tipoResidenteId" :value="String(tipoResidenteId)">Residente</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      <CargandoIndicador v-if="cargando && !personal.length" texto="Cargando personal del sector…" />
      <div v-else-if="errorCarga && !personal.length" class="aviso error" role="alert">
        <span>{{ errorCarga }}</span>
        <Button variant="blue" size="touch" type="button" @click="cargarPersonal(pagina)">Reintentar</Button>
      </div>
      <EstadoVacio v-else-if="!errorCatalogos && !cargando && !personal.length" :titulo="busqueda ? 'Sin coincidencias' : 'No hay personal activo'" :descripcion="busqueda ? 'No se encontraron personas con esa búsqueda.' : descripcionVacia" />
      <div v-else-if="!errorCatalogos" class="personas">
        <p v-if="cargando" class="actualizando" role="status">Actualizando listado…</p>
        <div v-if="errorCarga" class="aviso error" role="alert">
          <span>{{ errorCarga }}</span>
          <Button variant="blue" size="touch" type="button" @click="cargarPersonal(pagina)">Reintentar</Button>
        </div>
        <article v-for="persona in personal" :key="persona.id" class="persona">
          <div class="identidad">
            <span class="iniciales" aria-hidden="true">{{ persona.nombre.charAt(0) }}{{ persona.apellido.charAt(0) }}</span>
            <div>
              <h4>{{ persona.apellido }}, {{ persona.nombre }}</h4>
              <p>DNI {{ persona.dni }}</p>
              <span class="tipo-personal" :class="persona.tipo_personal.nombre === 'Residente' ? 'tipo-personal--residente' : 'tipo-personal--fijo'">{{ persona.tipo_personal.nombre }}</span>
            </div>
          </div>
          <div class="menu-persona"><span class="etiqueta">Tipo de menú</span><span class="menu">{{ persona.tipo_menu.nombre }}</span></div>
          <div v-if="persona.tipo_personal.nombre === 'Personal Fijo'" class="acciones-registro" :class="{ 'acciones-registro--confirmando': confirmarRetiroId === persona.id }">
            <div v-if="confirmarRetiroId === persona.id" class="confirmacion" role="group" :aria-label="`Confirmar retiro de ${persona.nombre} ${persona.apellido}`">
              <p>¿Retirar? Se conserva el historial.</p>
              <div class="confirmacion-acciones">
                <Button variant="red" size="touch" class="boton-confirmar-retiro" type="button" :disabled="retirandoId === persona.id" @click="retirar(persona)">{{ retirandoId === persona.id ? 'Retirando…' : 'Confirmar' }}</Button>
                <Button variant="red" size="touch" class="boton-cancelar-retiro" type="button" :disabled="retirandoId === persona.id" @click="confirmarRetiroId = null">Cancelar</Button>
              </div>
            </div>
            <div v-else class="acciones-persona">
              <Button variant="blue" size="touch" type="button" :disabled="retirandoId !== null" :aria-label="`Editar ficha de ${persona.nombre} ${persona.apellido}`" @click="abrirEdicion(persona)">Editar</Button>
              <Button variant="red" size="touch" type="button" :disabled="retirandoId !== null" :aria-label="`Retirar a ${persona.nombre} ${persona.apellido}`" @click="confirmarRetiroId = persona.id">Retirar</Button>
            </div>
          </div>
          <span v-else class="solo-consulta">Solo disponible para pedidos</span>
        </article>
        <nav v-if="totalPaginas > 1" class="paginacion" aria-label="Páginas del personal">
          <Button variant="outline" size="touch" type="button" :disabled="pagina <= 1 || cargando" @click="cargarPersonal(pagina - 1)">Anterior</Button>
          <span>Página {{ pagina }} de {{ totalPaginas }}</span>
          <Button variant="outline" size="touch" type="button" :disabled="pagina >= totalPaginas || cargando" @click="cargarPersonal(pagina + 1)">Siguiente</Button>
        </nav>
      </div>
    </section>
  </div>
</template>
