import { zodResolver } from '@hookform/resolvers/zod'
import { useEffect } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { toast } from 'sonner'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { getErrorMessage } from '@/lib/api-error'
import type { AccountRead } from '@/types/api'
import { useCreateAccount, useUpdateAccount } from '../hooks'
import { accountFormSchema, accountTypeLabels, type AccountFormValues } from '../schemas'

type AccountFormDialogProps = {
  open: boolean
  onOpenChange: (open: boolean) => void
  account?: AccountRead | null
}

export function AccountFormDialog({ open, onOpenChange, account }: AccountFormDialogProps) {
  const isEditing = Boolean(account)
  const createAccount = useCreateAccount()
  const updateAccount = useUpdateAccount()
  const isPending = createAccount.isPending || updateAccount.isPending

  const {
    register,
    control,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<AccountFormValues>({
    resolver: zodResolver(accountFormSchema),
    defaultValues: { name: '', bankName: '', type: 'checking', initialBalance: '0' },
  })

  useEffect(() => {
    if (open) {
      reset(
        account
          ? {
              name: account.name,
              bankName: account.bank_name ?? '',
              type: account.type,
              initialBalance: account.initial_balance,
            }
          : { name: '', bankName: '', type: 'checking', initialBalance: '0' },
      )
    }
  }, [open, account, reset])

  const onSubmit = handleSubmit((values) => {
    const payload = {
      name: values.name,
      bank_name: values.bankName || null,
      type: values.type,
      initial_balance: values.initialBalance.replace(',', '.'),
    }

    const mutation = isEditing
      ? updateAccount.mutateAsync({ id: account!.id, payload })
      : createAccount.mutateAsync(payload)

    mutation
      .then(() => {
        toast.success(isEditing ? 'Conta atualizada' : 'Conta criada')
        onOpenChange(false)
      })
      .catch((error) => toast.error(getErrorMessage(error)))
  })

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{isEditing ? 'Editar conta' : 'Nova conta bancária'}</DialogTitle>
        </DialogHeader>

        <form onSubmit={onSubmit} className="flex flex-col gap-4">
          <div className="flex flex-col gap-2">
            <Label htmlFor="name">Nome</Label>
            <Input id="name" {...register('name')} />
            {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
          </div>

          <div className="flex flex-col gap-2">
            <Label htmlFor="bankName">Banco</Label>
            <Input id="bankName" {...register('bankName')} />
          </div>

          <div className="flex flex-col gap-2">
            <Label>Tipo</Label>
            <Controller
              control={control}
              name="type"
              render={({ field }) => (
                <Select value={field.value} onValueChange={field.onChange}>
                  <SelectTrigger className="w-full">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {Object.entries(accountTypeLabels).map(([value, label]) => (
                      <SelectItem key={value} value={value}>
                        {label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              )}
            />
          </div>

          <div className="flex flex-col gap-2">
            <Label htmlFor="initialBalance">Saldo inicial</Label>
            <Input id="initialBalance" inputMode="decimal" {...register('initialBalance')} />
            {errors.initialBalance && (
              <p className="text-sm text-destructive">{errors.initialBalance.message}</p>
            )}
          </div>

          <DialogFooter>
            <Button type="submit" disabled={isPending}>
              {isPending ? 'Salvando...' : 'Salvar'}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}
