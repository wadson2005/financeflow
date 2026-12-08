import { apiClient } from '@/lib/api-client'
import type { UserRead, UserRole } from '@/types/api'

export type InviteUserPayload = {
  name: string
  email: string
  password: string
  role: UserRole
}

export type UpdateUserPayload = {
  role?: UserRole
  is_active?: boolean
}

export type UpdateProfilePayload = {
  name?: string
  email?: string
  avatar_url?: string | null
  password?: string
  current_password?: string
}

export async function updateProfile(payload: UpdateProfilePayload): Promise<UserRead> {
  const { data } = await apiClient.patch<UserRead>('/users/me', payload)
  return data
}

export async function listUsers(): Promise<UserRead[]> {
  const { data } = await apiClient.get<UserRead[]>('/users')
  return data
}

export async function inviteUser(payload: InviteUserPayload): Promise<UserRead> {
  const { data } = await apiClient.post<UserRead>('/users/invite', payload)
  return data
}

export async function updateUser(id: string, payload: UpdateUserPayload): Promise<UserRead> {
  const { data } = await apiClient.patch<UserRead>(`/users/${id}`, payload)
  return data
}
