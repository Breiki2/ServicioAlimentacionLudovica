import http from '@/api/http'
import type { Rol } from '@/constants/roles'

export interface Usuario {
  id: number
  email: string
  nombre: string
  apellido: string
  rol: Rol
  sector_id: number | null
  sector: { id: number; nombre: string } | null
}

export interface RespuestaLogin {
  token: string
  user: Usuario
}

export async function login(email: string, password: string): Promise<RespuestaLogin> {
  const { data } = await http.post<RespuestaLogin>('/auth/login', { email, password })
  return data
}

export async function loginConGoogle(credential: string): Promise<RespuestaLogin> {
  const { data } = await http.post<RespuestaLogin>('/auth/google', { credential })
  return data
}

export async function logout(): Promise<void> {
  await http.post('/auth/logout')
}

export async function obtenerUsuarioActual(): Promise<Usuario> {
  const { data } = await http.get<Usuario>('/auth/me')
  return data
}
