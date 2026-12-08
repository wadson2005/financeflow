import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useCallback } from 'react'
import { formatCurrency } from '@/lib/format'
import * as settingsApi from './api'

const ALERTS_KEY = ['settings', 'alerts']
const COMPANY_KEY = ['settings', 'company']

export function useAlertSettings() {
  return useQuery({ queryKey: ALERTS_KEY, queryFn: settingsApi.getAlertSettings })
}

export function useUpdateAlertSettings() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: settingsApi.updateAlertSettings,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ALERTS_KEY }),
  })
}

export function useCompanySettings() {
  return useQuery({
    queryKey: COMPANY_KEY,
    queryFn: settingsApi.getCompanySettings,
    staleTime: 5 * 60 * 1000,
  })
}

export function useUpdateCompanySettings() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: settingsApi.updateCompanySettings,
    onSuccess: (data) => queryClient.setQueryData(COMPANY_KEY, data),
  })
}

/** Currency formatter bound to the company's configured currency (RF18). */
export function useFormatCurrency() {
  const { data } = useCompanySettings()
  const currency = data?.currency ?? 'BRL'
  return useCallback((value: string | number) => formatCurrency(value, currency), [currency])
}
