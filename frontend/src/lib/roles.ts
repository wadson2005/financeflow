import type { UserRole } from '@/types/api'

export const roleLabels: Record<UserRole, string> = {
  admin: 'Administrador',
  financeiro: 'Financeiro',
  visualizador: 'Visualizador',
}
