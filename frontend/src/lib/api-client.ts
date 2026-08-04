import axios, { AxiosError, type InternalAxiosRequestConfig } from 'axios'
import {
  clearSession,
  finishBootstrapping,
  getAccessToken,
  getStoredRefreshToken,
  setSession,
} from '@/lib/auth-session'
import type { TokenPair } from '@/types/api'

const baseURL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1'

export const apiClient = axios.create({ baseURL })

// Separate instance for the refresh call itself, so it never goes through
// the response interceptor below and can't trigger infinite refresh loops.
// Exported so tests can mock it independently of `apiClient`.
export const refreshClient = axios.create({ baseURL })

apiClient.interceptors.request.use((config) => {
  const token = getAccessToken()
  if (token) {
    config.headers.set('Authorization', `Bearer ${token}`)
  }
  return config
})

/** Attempts a silent login from the stored refresh token on app boot. */
export async function bootstrapSession(): Promise<void> {
  if (!getStoredRefreshToken()) {
    finishBootstrapping()
    return
  }
  try {
    await refreshSession()
  } catch {
    clearSession()
  }
}

let refreshPromise: Promise<TokenPair> | null = null

async function refreshSession(): Promise<TokenPair> {
  const refreshToken = getStoredRefreshToken()
  if (!refreshToken) {
    throw new Error('No refresh token available')
  }
  const { data } = await refreshClient.post<TokenPair>('/auth/refresh', {
    refresh_token: refreshToken,
  })
  setSession(data)
  return data
}

type RetriableConfig = InternalAxiosRequestConfig & { _retried?: boolean }

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const config = error.config as RetriableConfig | undefined
    const isAuthEndpoint = config?.url?.startsWith('/auth/')

    if (error.response?.status !== 401 || !config || config._retried || isAuthEndpoint) {
      throw error
    }

    config._retried = true

    try {
      refreshPromise ??= refreshSession().finally(() => {
        refreshPromise = null
      })
      const tokens = await refreshPromise
      config.headers.set('Authorization', `Bearer ${tokens.access_token}`)
      return apiClient(config)
    } catch (refreshError) {
      clearSession()
      throw refreshError
    }
  },
)
