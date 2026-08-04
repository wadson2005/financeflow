import { apiClient } from '@/lib/api-client'
import type { TokenPair } from '@/types/api'
import type { LoginFormValues, SignupFormValues } from './schemas'

export async function login(values: LoginFormValues): Promise<TokenPair> {
  const { data } = await apiClient.post<TokenPair>('/auth/login', values)
  return data
}

export async function signup(values: SignupFormValues): Promise<TokenPair> {
  const { data } = await apiClient.post<TokenPair>('/auth/signup', {
    company_name: values.companyName,
    admin_name: values.adminName,
    email: values.email,
    password: values.password,
  })
  return data
}

export async function logout(refreshToken: string): Promise<void> {
  await apiClient.post('/auth/logout', { refresh_token: refreshToken })
}
