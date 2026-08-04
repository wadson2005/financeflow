import { apiClient } from '@/lib/api-client'
import type {
  CategoryType,
  RecurrenceFrequency,
  TransactionListResponse,
  TransactionRead,
  TransactionStatus,
} from '@/types/api'

export type TransactionPayload = {
  bank_account_id: string
  category_id: string
  cost_center_id?: string | null
  type: CategoryType
  amount: string
  description: string
  counterparty?: string | null
  due_date: string
  paid_date?: string | null
  status?: TransactionStatus
  recurrence?: RecurrenceFrequency | null
}

export type ListTransactionsParams = {
  date_from?: string
  date_to?: string
  bank_account_id?: string
  category_id?: string
  cost_center_id?: string
  status?: TransactionStatus
  search?: string
  limit?: number
  offset?: number
}

export async function listTransactions(
  params: ListTransactionsParams,
): Promise<TransactionListResponse> {
  const { data } = await apiClient.get<TransactionListResponse>('/transactions', { params })
  return data
}

export async function createTransaction(payload: TransactionPayload): Promise<TransactionRead> {
  const { data } = await apiClient.post<TransactionRead>('/transactions', payload)
  return data
}

export async function updateTransaction(
  id: string,
  payload: Partial<TransactionPayload>,
): Promise<TransactionRead> {
  const { data } = await apiClient.patch<TransactionRead>(`/transactions/${id}`, payload)
  return data
}

export async function deleteTransaction(id: string): Promise<void> {
  await apiClient.delete(`/transactions/${id}`)
}
