import { apiClient } from '@/lib/api-client'
import type { AlertSettings, CompanySettings } from '@/types/api'

export type AlertSettingsPayload = {
  alert_email_enabled?: boolean
  alert_notify_email?: string | null
}

export type CompanySettingsPayload = Partial<CompanySettings>

export async function getAlertSettings(): Promise<AlertSettings> {
  const { data } = await apiClient.get<AlertSettings>('/settings/alerts')
  return data
}

export async function updateAlertSettings(payload: AlertSettingsPayload): Promise<AlertSettings> {
  const { data } = await apiClient.patch<AlertSettings>('/settings/alerts', payload)
  return data
}

export async function getCompanySettings(): Promise<CompanySettings> {
  const { data } = await apiClient.get<CompanySettings>('/settings/company')
  return data
}

export async function updateCompanySettings(
  payload: CompanySettingsPayload,
): Promise<CompanySettings> {
  const { data } = await apiClient.patch<CompanySettings>('/settings/company', payload)
  return data
}
