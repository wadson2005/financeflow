import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import * as settingsApi from './api'

const QUERY_KEY = ['settings', 'alerts']

export function useAlertSettings() {
  return useQuery({ queryKey: QUERY_KEY, queryFn: settingsApi.getAlertSettings })
}

export function useUpdateAlertSettings() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: settingsApi.updateAlertSettings,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}
