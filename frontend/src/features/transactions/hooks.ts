import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { downloadBlob } from '@/lib/download'
import * as transactionsApi from './api'
import type { ListTransactionsParams, TransactionPayload } from './api'

const QUERY_KEY = 'transactions'

export function useTransactions(params: ListTransactionsParams) {
  return useQuery({
    queryKey: [QUERY_KEY, params],
    queryFn: () => transactionsApi.listTransactions(params),
    placeholderData: keepPreviousData,
  })
}

export function useCreateTransaction() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: transactionsApi.createTransaction,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [QUERY_KEY] }),
  })
}

export function useUpdateTransaction() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: Partial<TransactionPayload> }) =>
      transactionsApi.updateTransaction(id, payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [QUERY_KEY] }),
  })
}

export function useDeleteTransaction() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: transactionsApi.deleteTransaction,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [QUERY_KEY] }),
  })
}

export function useImportTransactions() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: transactionsApi.importTransactions,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [QUERY_KEY] }),
  })
}

export function useExportExcel() {
  return useMutation({
    mutationFn: transactionsApi.exportExcel,
    onSuccess: (blob) => downloadBlob(blob, 'lancamentos.xlsx'),
  })
}

export function useExportPdf() {
  return useMutation({
    mutationFn: transactionsApi.exportPdf,
    onSuccess: (blob) => downloadBlob(blob, 'resumo-financeiro.pdf'),
  })
}
