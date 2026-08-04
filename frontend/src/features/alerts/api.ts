import { apiClient } from '@/lib/api-client'
import type { AlertRead } from '@/types/api'

export async function listAlerts(): Promise<AlertRead[]> {
  const { data } = await apiClient.get<AlertRead[]>('/alerts')
  return data
}

export async function markAlertRead(id: string): Promise<AlertRead> {
  const { data } = await apiClient.patch<AlertRead>(`/alerts/${id}/read`)
  return data
}
