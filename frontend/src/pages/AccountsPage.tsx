import { Pencil, Plus, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { AccountFormDialog } from '@/features/accounts/components/AccountFormDialog'
import { useAccounts, useDeactivateAccount } from '@/features/accounts/hooks'
import { accountTypeLabels } from '@/features/accounts/schemas'
import { useFormatCurrency } from '@/features/settings/hooks'
import { getErrorMessage } from '@/lib/api-error'
import { useCanWrite } from '@/lib/permissions'
import type { AccountRead } from '@/types/api'

export function AccountsPage() {
  const { data: accounts, isLoading } = useAccounts()
  const deactivateAccount = useDeactivateAccount()
  const canWrite = useCanWrite()
  const formatCurrency = useFormatCurrency()

  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingAccount, setEditingAccount] = useState<AccountRead | null>(null)

  const openCreateDialog = () => {
    setEditingAccount(null)
    setDialogOpen(true)
  }

  const openEditDialog = (account: AccountRead) => {
    setEditingAccount(account)
    setDialogOpen(true)
  }

  const handleDeactivate = (account: AccountRead) => {
    deactivateAccount.mutate(account.id, {
      onSuccess: () => toast.success('Conta desativada'),
      onError: (error) => toast.error(getErrorMessage(error)),
    })
  }

  return (
    <div className="flex flex-col gap-4 p-4 sm:p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Contas bancárias</h1>
        {canWrite && (
          <Button onClick={openCreateDialog}>
            <Plus className="size-4" />
            Nova conta
          </Button>
        )}
      </div>

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Nome</TableHead>
              <TableHead>Banco</TableHead>
              <TableHead>Tipo</TableHead>
              <TableHead>Saldo inicial</TableHead>
              <TableHead>Status</TableHead>
              {canWrite && <TableHead className="w-24" />}
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && (
              <TableRow>
                <TableCell colSpan={6} className="text-center text-muted-foreground">
                  Carregando...
                </TableCell>
              </TableRow>
            )}
            {!isLoading && accounts?.length === 0 && (
              <TableRow>
                <TableCell colSpan={6} className="text-center text-muted-foreground">
                  Nenhuma conta cadastrada ainda.
                </TableCell>
              </TableRow>
            )}
            {accounts?.map((account) => (
              <TableRow key={account.id}>
                <TableCell className="font-medium">{account.name}</TableCell>
                <TableCell>{account.bank_name ?? '—'}</TableCell>
                <TableCell>{accountTypeLabels[account.type]}</TableCell>
                <TableCell className="tabular-nums">{formatCurrency(account.initial_balance)}</TableCell>
                <TableCell>
                  <Badge variant={account.is_active ? 'default' : 'secondary'}>
                    {account.is_active ? 'Ativa' : 'Inativa'}
                  </Badge>
                </TableCell>
                {canWrite && (
                  <TableCell className="flex justify-end gap-1">
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      aria-label="Editar"
                      onClick={() => openEditDialog(account)}
                    >
                      <Pencil className="size-4" />
                    </Button>
                    {account.is_active && (
                      <Button
                        variant="ghost"
                        size="icon-sm"
                        aria-label="Desativar"
                        onClick={() => handleDeactivate(account)}
                      >
                        <Trash2 className="size-4" />
                      </Button>
                    )}
                  </TableCell>
                )}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>

      <AccountFormDialog open={dialogOpen} onOpenChange={setDialogOpen} account={editingAccount} />
    </div>
  )
}
