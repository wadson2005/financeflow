import { apiClient } from '@/lib/api-client'
import type { CostCenterRead } from '@/types/api'

export type CostCenterPayload = {
  name: string
}

export async function listCostCenters(): Promise<CostCenterRead[]> {
  const { data } = await apiClient.get<CostCenterRead[]>('/cost-centers')
  return data
}

export async function createCostCenter(payload: CostCenterPayload): Promise<CostCenterRead> {
  const { data } = await apiClient.post<CostCenterRead>('/cost-centers', payload)
  return data
}

export async function updateCostCenter(
  id: string,
  payload: Partial<CostCenterPayload>,
): Promise<CostCenterRead> {
  const { data } = await apiClient.patch<CostCenterRead>(`/cost-centers/${id}`, payload)
  return data
}

export async function deactivateCostCenter(id: string): Promise<void> {
  await apiClient.delete(`/cost-centers/${id}`)
}
