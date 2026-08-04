import { Navigate, Outlet } from 'react-router-dom'
import { useSession } from '@/lib/use-session'

export function ProtectedRoute() {
  const { accessToken } = useSession()

  if (!accessToken) {
    return <Navigate to="/login" replace />
  }

  return <Outlet />
}
