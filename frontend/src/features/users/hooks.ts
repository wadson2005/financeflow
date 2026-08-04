import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import * as usersApi from './api'

const QUERY_KEY = ['users']

export function useUsers() {
  return useQuery({ queryKey: QUERY_KEY, queryFn: usersApi.listUsers })
}

export function useInviteUser() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: usersApi.inviteUser,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}

export function useUpdateUser() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: usersApi.UpdateUserPayload }) =>
      usersApi.updateUser(id, payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: QUERY_KEY }),
  })
}
