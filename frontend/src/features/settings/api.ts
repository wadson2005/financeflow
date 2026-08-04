import { apiClient } from '@/lib/api-client'
import type { AlertSettings } from '@/types/api'

export type AlertSettingsPayload = {
  alert_email_enabled?: boolean
  alert_notify_email?: string | null
}

export async function getAlertSettings(): Promise<AlertSettings> {
  const { data } = await apiClient.get<AlertSettings>('/settings/alerts')
  return data
}

export async function updateAlertSettings(payload: AlertSettingsPayload): Promise<AlertSettings> {
  const { data } = await apiClient.patch<AlertSettings>('/settings/alerts', payload)
  return data
}
