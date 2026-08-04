import { useSession } from './use-session'

/** Mirrors the backend's RN08: admin and financeiro can write, visualizador is read-only. */
export function useCanWrite(): boolean {
  const { user } = useSession()
  return user?.role === 'admin' || user?.role === 'financeiro'
}

export function useIsAdmin(): boolean {
  const { user } = useSession()
  return user?.role === 'admin'
}
