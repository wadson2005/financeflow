import { useMutation } from '@tanstack/react-query'
import { clearSession, getStoredRefreshToken, setSession } from '@/lib/auth-session'
import * as authApi from './api'
import type { LoginFormValues, SignupFormValues } from './schemas'

export function useLogin() {
  return useMutation({
    mutationFn: (values: LoginFormValues) => authApi.login(values),
    onSuccess: (tokens) => setSession(tokens),
  })
}

export function useSignup() {
  return useMutation({
    mutationFn: (values: SignupFormValues) => authApi.signup(values),
    onSuccess: (tokens) => setSession(tokens),
  })
}

export function useLogout() {
  return useMutation({
    mutationFn: async () => {
      const refreshToken = getStoredRefreshToken()
      if (refreshToken) {
        await authApi.logout(refreshToken).catch(() => undefined)
      }
    },
    onSettled: () => clearSession(),
  })
}
