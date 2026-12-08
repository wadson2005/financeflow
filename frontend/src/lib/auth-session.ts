import type { TokenPair, UserRead } from '@/types/api'

const REFRESH_TOKEN_KEY = 'financeflow-refresh-token'

type SessionState = {
  accessToken: string | null
  user: UserRead | null
  /** True until the initial silent-refresh attempt on app boot resolves. */
  isBootstrapping: boolean
}

let state: SessionState = {
  accessToken: null,
  user: null,
  isBootstrapping: true,
}

const listeners = new Set<() => void>()

function emit() {
  for (const listener of listeners) listener()
}

export function subscribe(listener: () => void): () => void {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

export function getSnapshot(): SessionState {
  return state
}

export function getAccessToken(): string | null {
  return state.accessToken
}

export function getStoredRefreshToken(): string | null {
  return localStorage.getItem(REFRESH_TOKEN_KEY)
}

export function setSession(tokens: TokenPair) {
  localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token)
  state = {
    accessToken: tokens.access_token,
    user: tokens.user,
    isBootstrapping: false,
  }
  emit()
}

/** Replaces the cached user after a profile edit, keeping the current tokens. */
export function updateSessionUser(user: UserRead) {
  if (!state.accessToken) return
  state = { ...state, user }
  emit()
}

export function clearSession() {
  localStorage.removeItem(REFRESH_TOKEN_KEY)
  state = { accessToken: null, user: null, isBootstrapping: false }
  emit()
}

export function finishBootstrapping() {
  if (!state.isBootstrapping) return
  state = { ...state, isBootstrapping: false }
  emit()
}
