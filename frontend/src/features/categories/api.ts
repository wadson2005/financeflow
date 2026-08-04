import { apiClient } from '@/lib/api-client'
import type { CategoryRead, CategoryType } from '@/types/api'

export type CategoryPayload = {
  name: string
  type: CategoryType
  parent_id?: string | null
}

export async function listCategories(): Promise<CategoryRead[]> {
  const { data } = await apiClient.get<CategoryRead[]>('/categories')
  return data
}

export async function createCategory(payload: CategoryPayload): Promise<CategoryRead> {
  const { data } = await apiClient.post<CategoryRead>('/categories', payload)
  return data
}

export async function updateCategory(
  id: string,
  payload: Partial<CategoryPayload>,
): Promise<CategoryRead> {
  const { data } = await apiClient.patch<CategoryRead>(`/categories/${id}`, payload)
  return data
}

export async function deactivateCategory(id: string): Promise<void> {
  await apiClient.delete(`/categories/${id}`)
}
