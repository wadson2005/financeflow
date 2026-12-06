import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { updateSessionUser } from '@/lib/auth-session'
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

export function useUpdateProfile() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: usersApi.updateProfile,
    onSuccess: (user) => {
      updateSessionUser(user)
      queryClient.invalidateQueries({ queryKey: QUERY_KEY })
    },
  })
}
