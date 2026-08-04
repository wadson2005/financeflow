import { zodResolver } from '@hookform/resolvers/zod'
import { useEffect } from 'react'
import { useForm } from 'react-hook-form'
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
import { getErrorMessage } from '@/lib/api-error'
import type { CostCenterRead } from '@/types/api'
import { useCreateCostCenter, useUpdateCostCenter } from '../hooks'
import { costCenterFormSchema, type CostCenterFormValues } from '../schemas'

type CostCenterFormDialogProps = {
  open: boolean
  onOpenChange: (open: boolean) => void
  costCenter?: CostCenterRead | null
}

export function CostCenterFormDialog({
  open,
  onOpenChange,
  costCenter,
}: CostCenterFormDialogProps) {
  const isEditing = Boolean(costCenter)
  const createCostCenter = useCreateCostCenter()
  const updateCostCenter = useUpdateCostCenter()
  const isPending = createCostCenter.isPending || updateCostCenter.isPending

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<CostCenterFormValues>({
    resolver: zodResolver(costCenterFormSchema),
    defaultValues: { name: '' },
  })

  useEffect(() => {
    if (open) {
      reset({ name: costCenter?.name ?? '' })
    }
  }, [open, costCenter, reset])

  const onSubmit = handleSubmit((values) => {
    const mutation = isEditing
      ? updateCostCenter.mutateAsync({ id: costCenter!.id, payload: values })
      : createCostCenter.mutateAsync(values)

    mutation
      .then(() => {
        toast.success(isEditing ? 'Centro de custo atualizado' : 'Centro de custo criado')
        onOpenChange(false)
      })
      .catch((error) => toast.error(getErrorMessage(error)))
  })

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{isEditing ? 'Editar centro de custo' : 'Novo centro de custo'}</DialogTitle>
        </DialogHeader>

        <form onSubmit={onSubmit} className="flex flex-col gap-4">
          <div className="flex flex-col gap-2">
            <Label htmlFor="name">Nome</Label>
            <Input id="name" {...register('name')} />
            {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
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
