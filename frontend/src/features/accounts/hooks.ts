import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import * as accountsApi from './api'

const QUERY_KEY = ['accounts']

export function useAccounts() {
  return useQuery({ queryKey: QUERY_KEY, queryFn: accountsApi.listAccounts })
}

export function useCreateAccount() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: accountsApi.createAccount,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}

export function useUpdateAccount() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: Partial<accountsApi.AccountPayload> }) =>
      accountsApi.updateAccount(id, payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}

export function useDeactivateAccount() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: accountsApi.deactivateAccount,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}
