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
import { CostCenterFormDialog } from '@/features/cost-centers/components/CostCenterFormDialog'
import { useCostCenters, useDeactivateCostCenter } from '@/features/cost-centers/hooks'
import { getErrorMessage } from '@/lib/api-error'
import { useCanWrite } from '@/lib/permissions'
import type { CostCenterRead } from '@/types/api'

export function CostCentersPage() {
  const { data: costCenters, isLoading } = useCostCenters()
  const deactivateCostCenter = useDeactivateCostCenter()
  const canWrite = useCanWrite()

  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingCostCenter, setEditingCostCenter] = useState<CostCenterRead | null>(null)

  const openCreateDialog = () => {
    setEditingCostCenter(null)
    setDialogOpen(true)
  }

  const openEditDialog = (costCenter: CostCenterRead) => {
    setEditingCostCenter(costCenter)
    setDialogOpen(true)
  }

  const handleDeactivate = (costCenter: CostCenterRead) => {
    deactivateCostCenter.mutate(costCenter.id, {
      onSuccess: () => toast.success('Centro de custo desativado'),
      onError: (error) => toast.error(getErrorMessage(error)),
    })
  }

  return (
    <div className="flex flex-col gap-4 p-4 sm:p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Centros de custo</h1>
        {canWrite && (
          <Button onClick={openCreateDialog}>
            <Plus className="size-4" />
            Novo centro de custo
          </Button>
        )}
      </div>

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Nome</TableHead>
              <TableHead>Status</TableHead>
              {canWrite && <TableHead className="w-24" />}
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading && (
              <TableRow>
                <TableCell colSpan={3} className="text-center text-muted-foreground">
                  Carregando...
                </TableCell>
              </TableRow>
            )}
            {!isLoading && costCenters?.length === 0 && (
              <TableRow>
                <TableCell colSpan={3} className="text-center text-muted-foreground">
                  Nenhum centro de custo cadastrado ainda.
                </TableCell>
              </TableRow>
            )}
            {costCenters?.map((costCenter) => (
              <TableRow key={costCenter.id}>
                <TableCell className="font-medium">{costCenter.name}</TableCell>
                <TableCell>
                  <Badge variant={costCenter.is_active ? 'default' : 'secondary'}>
                    {costCenter.is_active ? 'Ativo' : 'Inativo'}
                  </Badge>
                </TableCell>
                {canWrite && (
                  <TableCell className="flex justify-end gap-1">
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      aria-label="Editar"
                      onClick={() => openEditDialog(costCenter)}
                    >
                      <Pencil className="size-4" />
                    </Button>
                    {costCenter.is_active && (
                      <Button
                        variant="ghost"
                        size="icon-sm"
                        aria-label="Desativar"
                        onClick={() => handleDeactivate(costCenter)}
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

      <CostCenterFormDialog
        open={dialogOpen}
        onOpenChange={setDialogOpen}
        costCenter={editingCostCenter}
      />
    </div>
  )
}
