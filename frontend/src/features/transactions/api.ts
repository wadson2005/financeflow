import { apiClient } from '@/lib/api-client'
import type {
  CategoryType,
  RecurrenceFrequency,
  TransactionImportResponse,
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
  /** Create-only: total occurrences to generate for a recurring entry. */
  recurrence_count?: number | null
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

export async function importTransactions(
  transactions: TransactionPayload[],
): Promise<TransactionImportResponse> {
  const { data } = await apiClient.post<TransactionImportResponse>('/transactions/import', {
    transactions,
  })
  return data
}

export async function exportExcel(params: ListTransactionsParams): Promise<Blob> {
  const { data } = await apiClient.get('/transactions/export/excel', {
    params,
    responseType: 'blob',
  })
  return data
}

export async function exportPdf(params: ListTransactionsParams): Promise<Blob> {
  const { data } = await apiClient.get('/transactions/export/pdf', {
    params,
    responseType: 'blob',
  })
  return data
}
