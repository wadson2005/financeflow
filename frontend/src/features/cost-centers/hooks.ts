import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import * as costCentersApi from './api'

const QUERY_KEY = ['cost-centers']

export function useCostCenters() {
  return useQuery({ queryKey: QUERY_KEY, queryFn: costCentersApi.listCostCenters })
}

export function useCreateCostCenter() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: costCentersApi.createCostCenter,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}

export function useUpdateCostCenter() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({
      id,
      payload,
    }: {
      id: string
      payload: Partial<costCentersApi.CostCenterPayload>
    }) => costCentersApi.updateCostCenter(id, payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}

export function useDeactivateCostCenter() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: costCentersApi.deactivateCostCenter,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}
