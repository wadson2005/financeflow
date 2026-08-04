import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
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
