import { apiClient } from '@/lib/api-client'
import type {
  CashFlowResponse,
  CategoryBreakdown,
  DashboardInsights,
  DashboardSummary,
} from '@/types/api'

export type DashboardParams = {
  date_from?: string
  date_to?: string
}

export async function getSummary(params: DashboardParams): Promise<DashboardSummary> {
  const { data } = await apiClient.get<DashboardSummary>('/dashboard/summary', { params })
  return data
}

export async function getCashFlow(params: DashboardParams): Promise<CashFlowResponse> {
  const { data } = await apiClient.get<CashFlowResponse>('/dashboard/cash-flow', { params })
  return data
}

export async function getInsights(params: DashboardParams): Promise<DashboardInsights> {
  const { data } = await apiClient.get<DashboardInsights>('/dashboard/insights', { params })
  return data
}

export async function getCategoryBreakdown(params: DashboardParams): Promise<CategoryBreakdown> {
  const { data } = await apiClient.get<CategoryBreakdown>('/dashboard/by-category', { params })
  return data
}
