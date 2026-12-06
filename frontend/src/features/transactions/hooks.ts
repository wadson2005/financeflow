import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { todayIso } from '@/lib/date-periods'
import { downloadBlob } from '@/lib/download'
import * as transactionsApi from './api'
import type { ListTransactionsParams, TransactionPayload } from './api'

const QUERY_KEY = 'transactions'

/** Anything derived from transactions must refresh after a write. */
function invalidateTransactionData(queryClient: ReturnType<typeof useQueryClient>) {
  return Promise.all([
    queryClient.invalidateQueries({ queryKey: [QUERY_KEY] }),
    queryClient.invalidateQueries({ queryKey: ['dashboard'] }),
    queryClient.invalidateQueries({ queryKey: ['alerts'] }),
  ])
}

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
    onSuccess: () => invalidateTransactionData(queryClient),
  })
}

export function useUpdateTransaction() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: Partial<TransactionPayload> }) =>
      transactionsApi.updateTransaction(id, payload),
    onSuccess: () => invalidateTransactionData(queryClient),
  })
}

export function useDeleteTransaction() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: transactionsApi.deleteTransaction,
    onSuccess: () => invalidateTransactionData(queryClient),
  })
}

export function useImportTransactions() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: transactionsApi.importTransactions,
    onSuccess: () => invalidateTransactionData(queryClient),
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

export function useMarkTransactionPaid() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) =>
      transactionsApi.updateTransaction(id, { status: 'paid', paid_date: todayIso() }),
    onSuccess: () => invalidateTransactionData(queryClient),
  })
}
