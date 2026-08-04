import { useQuery } from '@tanstack/react-query'
import * as dashboardApi from './api'
import type { DashboardParams } from './api'

export function useDashboardSummary(params: DashboardParams) {
  return useQuery({
    queryKey: ['dashboard', 'summary', params],
    queryFn: () => dashboardApi.getSummary(params),
  })
}

export function useCashFlow(params: DashboardParams) {
  return useQuery({
    queryKey: ['dashboard', 'cash-flow', params],
    queryFn: () => dashboardApi.getCashFlow(params),
  })
}
