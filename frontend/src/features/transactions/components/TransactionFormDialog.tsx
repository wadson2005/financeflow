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
import { useAccounts } from '@/features/accounts/hooks'
import { useCategories } from '@/features/categories/hooks'
import { useCostCenters } from '@/features/cost-centers/hooks'
import { getErrorMessage } from '@/lib/api-error'
import { todayIso } from '@/lib/date-periods'
import type { TransactionRead } from '@/types/api'
import { useCreateTransaction, useUpdateTransaction } from '../hooks'
import {
  MAX_RECURRENCE_OCCURRENCES,
  NO_COST_CENTER,
  NO_RECURRENCE,
  recurrenceLabels,
  transactionFormSchema,
  transactionStatusLabels,
  transactionTypeLabels,
  type TransactionFormValues,
} from '../schemas'

type TransactionFormDialogProps = {
  open: boolean
  onOpenChange: (open: boolean) => void
  transaction?: TransactionRead | null
}

const emptyDefaults: TransactionFormValues = {
  type: 'expense',
  bankAccountId: '',
  categoryId: '',
  costCenterId: NO_COST_CENTER,
  amount: '',
  description: '',
  counterparty: '',
  dueDate: '',
  paidDate: '',
  status: 'pending',
  recurrence: NO_RECURRENCE,
  recurrenceCount: '12',
}

export function TransactionFormDialog({
  open,
  onOpenChange,
  transaction,
}: TransactionFormDialogProps) {
  const isEditing = Boolean(transaction)
  const { data: accounts } = useAccounts()
  const { data: categories } = useCategories()
  const { data: costCenters } = useCostCenters()
  const createTransaction = useCreateTransaction()
  const updateTransaction = useUpdateTransaction()
  const isPending = createTransaction.isPending || updateTransaction.isPending

  const {
    register,
    control,
    watch,
    setValue,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<TransactionFormValues>({
    resolver: zodResolver(transactionFormSchema),
    defaultValues: emptyDefaults,
  })

  const selectedType = watch('type')
  const selectedRecurrence = watch('recurrence')

  useEffect(() => {
    if (open) {
      reset(
        transaction
          ? {
              type: transaction.type,
              bankAccountId: transaction.bank_account_id,
              categoryId: transaction.category_id,
              costCenterId: transaction.cost_center_id ?? NO_COST_CENTER,
              amount: transaction.amount,
              description: transaction.description,
              counterparty: transaction.counterparty ?? '',
              dueDate: transaction.due_date,
              paidDate: transaction.paid_date ?? '',
              status: transaction.status,
              recurrence: transaction.recurrence ?? NO_RECURRENCE,
              recurrenceCount: '12',
            }
          : emptyDefaults,
      )
    }
  }, [open, transaction, reset])

  const categoryOptions = (categories ?? []).filter((c) => c.type === selectedType)

  const onSubmit = handleSubmit((values) => {
    const payload = {
      bank_account_id: values.bankAccountId,
      category_id: values.categoryId,
      cost_center_id: values.costCenterId !== NO_COST_CENTER ? values.costCenterId : null,
      type: values.type,
      amount: values.amount.replace(',', '.'),
      description: values.description,
      counterparty: values.counterparty || null,
      due_date: values.dueDate,
      // A paid entry without a payment date is assumed paid today.
      paid_date: values.paidDate || (values.status === 'paid' ? todayIso() : null),
      status: values.status,
      recurrence: values.recurrence !== NO_RECURRENCE ? values.recurrence : null,
    }
    const occurrences =
      !isEditing && values.recurrence !== NO_RECURRENCE ? Number(values.recurrenceCount) : null

    const mutation = isEditing
      ? updateTransaction.mutateAsync({ id: transaction!.id, payload })
      : createTransaction.mutateAsync({ ...payload, recurrence_count: occurrences })

    mutation
      .then(() => {
        toast.success(
          isEditing
            ? 'Lançamento atualizado'
            : occurrences
              ? `${occurrences} lançamentos criados`
              : 'Lançamento criado',
        )
        onOpenChange(false)
      })
      .catch((error) => toast.error(getErrorMessage(error)))
  })

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>{isEditing ? 'Editar lançamento' : 'Novo lançamento'}</DialogTitle>
        </DialogHeader>

        <form onSubmit={onSubmit} className="flex flex-col gap-4">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="flex flex-col gap-2">
              <Label>Tipo</Label>
              <Controller
                control={control}
                name="type"
                render={({ field }) => (
                  <Select
                    value={field.value}
                    onValueChange={(value) => {
                      field.onChange(value)
                      setValue('categoryId', '')
                    }}
                  >
                    <SelectTrigger className="w-full">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {Object.entries(transactionTypeLabels).map(([value, label]) => (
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
              <Label>Status</Label>
              <Controller
                control={control}
                name="status"
                render={({ field }) => (
                  <Select value={field.value} onValueChange={field.onChange}>
                    <SelectTrigger className="w-full">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {Object.entries(transactionStatusLabels).map(([value, label]) => (
                        <SelectItem key={value} value={value}>
                          {label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                )}
              />
            </div>
          </div>

          <div className="flex flex-col gap-2">
            <Label htmlFor="description">Descrição</Label>
            <Input id="description" {...register('description')} />
            {errors.description && (
              <p className="text-sm text-destructive">{errors.description.message}</p>
            )}
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="flex flex-col gap-2">
              <Label>Conta</Label>
              <Controller
                control={control}
                name="bankAccountId"
                render={({ field }) => (
                  <Select value={field.value} onValueChange={field.onChange}>
                    <SelectTrigger className="w-full">
                      <SelectValue placeholder="Selecione" />
                    </SelectTrigger>
                    <SelectContent>
                      {(accounts ?? []).map((account) => (
                        <SelectItem key={account.id} value={account.id}>
                          {account.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                )}
              />
              {errors.bankAccountId && (
                <p className="text-sm text-destructive">{errors.bankAccountId.message}</p>
              )}
            </div>

            <div className="flex flex-col gap-2">
              <Label>Categoria</Label>
              <Controller
                control={control}
                name="categoryId"
                render={({ field }) => (
                  <Select value={field.value} onValueChange={field.onChange}>
                    <SelectTrigger className="w-full">
                      <SelectValue placeholder="Selecione" />
                    </SelectTrigger>
                    <SelectContent>
                      {categoryOptions.map((category) => (
                        <SelectItem key={category.id} value={category.id}>
                          {category.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                )}
              />
              {errors.categoryId && (
                <p className="text-sm text-destructive">{errors.categoryId.message}</p>
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="flex flex-col gap-2">
              <Label htmlFor="amount">Valor</Label>
              <Input id="amount" inputMode="decimal" {...register('amount')} />
              {errors.amount && (
                <p className="text-sm text-destructive">{errors.amount.message}</p>
              )}
            </div>

            <div className="flex flex-col gap-2">
              <Label>Centro de custo</Label>
              <Controller
                control={control}
                name="costCenterId"
                render={({ field }) => (
                  <Select value={field.value} onValueChange={field.onChange}>
                    <SelectTrigger className="w-full">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value={NO_COST_CENTER}>Nenhum</SelectItem>
                      {(costCenters ?? []).map((costCenter) => (
                        <SelectItem key={costCenter.id} value={costCenter.id}>
                          {costCenter.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                )}
              />
            </div>
          </div>

          <div className="flex flex-col gap-2">
            <Label htmlFor="counterparty">Cliente / fornecedor (opcional)</Label>
            <Input id="counterparty" {...register('counterparty')} />
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="flex flex-col gap-2">
              <Label htmlFor="dueDate">Vencimento</Label>
              <Input id="dueDate" type="date" {...register('dueDate')} />
              {errors.dueDate && (
                <p className="text-sm text-destructive">{errors.dueDate.message}</p>
              )}
            </div>

            <div className="flex flex-col gap-2">
              <Label htmlFor="paidDate">Data de pagamento (opcional)</Label>
              <Input id="paidDate" type="date" {...register('paidDate')} />
            </div>
          </div>

          {!isEditing && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div className="flex flex-col gap-2">
                <Label>Repetir</Label>
                <Controller
                  control={control}
                  name="recurrence"
                  render={({ field }) => (
                    <Select
                      value={field.value}
                      onValueChange={(value) => value && field.onChange(value)}
                    >
                      <SelectTrigger className="w-full">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {Object.entries(recurrenceLabels).map(([value, label]) => (
                          <SelectItem key={value} value={value}>
                            {label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  )}
                />
              </div>

              {selectedRecurrence !== NO_RECURRENCE && (
                <div className="flex flex-col gap-2">
                  <Label htmlFor="recurrenceCount">Nº de ocorrências</Label>
                  <Input
                    id="recurrenceCount"
                    type="number"
                    min={2}
                    max={MAX_RECURRENCE_OCCURRENCES}
                    {...register('recurrenceCount')}
                  />
                  {errors.recurrenceCount && (
                    <p className="text-sm text-destructive">{errors.recurrenceCount.message}</p>
                  )}
                </div>
              )}
              {selectedRecurrence !== NO_RECURRENCE && (
                <p className="text-xs sm:col-span-2 text-muted-foreground">
                  As próximas ocorrências são criadas como pendentes, a partir do vencimento
                  informado.
                </p>
              )}
            </div>
          )}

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
