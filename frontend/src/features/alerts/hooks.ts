import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import * as alertsApi from './api'

const QUERY_KEY = ['alerts']

export function useAlerts() {
  return useQuery({ queryKey: QUERY_KEY, queryFn: alertsApi.listAlerts })
}

export function useMarkAlertRead() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: alertsApi.markAlertRead,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}
