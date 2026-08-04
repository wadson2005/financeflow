import { apiClient } from '@/lib/api-client'
import type { AccountRead, AccountType } from '@/types/api'

export type AccountPayload = {
  name: string
  bank_name?: string | null
  type?: AccountType
  initial_balance?: string
}

export async function listAccounts(): Promise<AccountRead[]> {
  const { data } = await apiClient.get<AccountRead[]>('/accounts')
  return data
}

export async function createAccount(payload: AccountPayload): Promise<AccountRead> {
  const { data } = await apiClient.post<AccountRead>('/accounts', payload)
  return data
}

export async function updateAccount(
  id: string,
  payload: Partial<AccountPayload>,
): Promise<AccountRead> {
  const { data } = await apiClient.patch<AccountRead>(`/accounts/${id}`, payload)
  return data
}

export async function deactivateAccount(id: string): Promise<void> {
  await apiClient.delete(`/accounts/${id}`)
}
