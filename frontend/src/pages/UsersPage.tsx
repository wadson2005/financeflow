import { Plus } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { InviteUserDialog } from '@/features/users/components/InviteUserDialog'
import { useUpdateUser, useUsers } from '@/features/users/hooks'
import { getErrorMessage } from '@/lib/api-error'
import { useIsAdmin } from '@/lib/permissions'
import { roleLabels } from '@/lib/roles'
import { useSession } from '@/lib/use-session'
import type { UserRole } from '@/types/api'

export function UsersPage() {
  const { data: users, isLoading } = useUsers()
  const updateUser = useUpdateUser()
  const isAdmin = useIsAdmin()
  const { user: currentUser } = useSession()

  const [dialogOpen, setDialogOpen] = useState(false)

  const handleRoleChange = (userId: string, role: UserRole) => {
    updateUser.mutate(
      { id: userId, payload: { role } },
      {
        onSuccess: () => toast.success('Papel atualizado'),
        onError: (error) => toast.error(getErrorMessage(error)),
      },
    )
  }

  const handleToggleActive = (userId: string, isActive: boolean) => {
    updateUser.mutate(
      { id: userId, payload: { is_active: !isActive } },
      {
        onSuccess: () => toast.success(isActive ? 'Usuário desativado' : 'Usuário ativado'),
        onError: (error) => toast.error(getErrorMessage(error)),
      },
    )
  }

  return (
    <div className="flex flex-col gap-4 p-4 sm:p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Usuários</h1>
        {isAdmin && (
          <Button onClick={() => setDialogOpen(true)}>
            <Plus className="size-4" />
            Convidar usuário
          </Button>
        )}
      </div>

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Nome</TableHead>
              <TableHead>E-mail</TableHead>
              <TableHead>Papel</TableHead>
              <TableHead>Status</TableHead>
              {isAdmin && <TableHead className="w-32" />}
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && (
              <TableRow>
                <TableCell colSpan={5} className="text-center text-muted-foreground">
                  Carregando...
                </TableCell>
              </TableRow>
            )}
            {users?.map((user) => {
              const isSelf = user.id === currentUser?.id
              return (
                <TableRow key={user.id}>
                  <TableCell className="font-medium">{user.name}</TableCell>
                  <TableCell>{user.email}</TableCell>
                  <TableCell>
                    {isAdmin && !isSelf ? (
                      <Select
                        value={user.role}
                        onValueChange={(role) => handleRoleChange(user.id, role as UserRole)}
                      >
                        <SelectTrigger size="sm" className="w-40">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          {Object.entries(roleLabels).map(([value, label]) => (
                            <SelectItem key={value} value={value}>
                              {label}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    ) : (
                      roleLabels[user.role]
                    )}
                  </TableCell>
                  <TableCell>
                    <Badge variant={user.is_active ? 'default' : 'secondary'}>
                      {user.is_active ? 'Ativo' : 'Inativo'}
                    </Badge>
                  </TableCell>
                  {isAdmin && (
                    <TableCell>
                      {!isSelf && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleToggleActive(user.id, user.is_active)}
                        >
                          {user.is_active ? 'Desativar' : 'Ativar'}
                        </Button>
                      )}
                    </TableCell>
                  )}
                </TableRow>
              )
            })}
          </TableBody>
        </Table>
      </div>

      <InviteUserDialog open={dialogOpen} onOpenChange={setDialogOpen} />
    </div>
  )
}
