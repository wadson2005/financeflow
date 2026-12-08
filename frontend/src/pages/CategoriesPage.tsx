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
import { CategoryFormDialog } from '@/features/categories/components/CategoryFormDialog'
import { useCategories, useDeactivateCategory } from '@/features/categories/hooks'
import { categoryTypeLabels } from '@/features/categories/schemas'
import { getErrorMessage } from '@/lib/api-error'
import { useCanWrite } from '@/lib/permissions'
import type { CategoryRead } from '@/types/api'

export function CategoriesPage() {
  const { data: categories, isLoading } = useCategories()
  const deactivateCategory = useDeactivateCategory()
  const canWrite = useCanWrite()

  const [dialogOpen, setDialogOpen] = useState(false)
  const [editingCategory, setEditingCategory] = useState<CategoryRead | null>(null)

  const categoryById = new Map((categories ?? []).map((c) => [c.id, c]))

  const openCreateDialog = () => {
    setEditingCategory(null)
    setDialogOpen(true)
  }

  const openEditDialog = (category: CategoryRead) => {
    setEditingCategory(category)
    setDialogOpen(true)
  }

  const handleDeactivate = (category: CategoryRead) => {
    deactivateCategory.mutate(category.id, {
      onSuccess: () => toast.success('Categoria desativada'),
      onError: (error) => toast.error(getErrorMessage(error)),
    })
  }

  return (
    <div className="flex flex-col gap-4 p-4 sm:p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Categorias</h1>
        {canWrite && (
          <Button onClick={openCreateDialog}>
            <Plus className="size-4" />
            Nova categoria
          </Button>
        )}
      </div>

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Nome</TableHead>
              <TableHead>Tipo</TableHead>
              <TableHead>Categoria pai</TableHead>
              <TableHead>Status</TableHead>
              {canWrite && <TableHead className="w-24" />}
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
            {!isLoading && categories?.length === 0 && (
              <TableRow>
                <TableCell colSpan={5} className="text-center text-muted-foreground">
                  Nenhuma categoria cadastrada ainda.
                </TableCell>
              </TableRow>
            )}
            {categories?.map((category) => (
              <TableRow key={category.id}>
                <TableCell className="font-medium">{category.name}</TableCell>
                <TableCell>{categoryTypeLabels[category.type]}</TableCell>
                <TableCell>
                  {category.parent_id ? (categoryById.get(category.parent_id)?.name ?? '—') : '—'}
                </TableCell>
                <TableCell>
                  <Badge variant={category.is_active ? 'default' : 'secondary'}>
                    {category.is_active ? 'Ativa' : 'Inativa'}
                  </Badge>
                </TableCell>
                {canWrite && (
                  <TableCell className="flex justify-end gap-1">
                    <Button
                      variant="ghost"
                      size="icon-sm"
                      aria-label="Editar"
                      onClick={() => openEditDialog(category)}
                    >
                      <Pencil className="size-4" />
                    </Button>
                    {category.is_active && (
                      <Button
                        variant="ghost"
                        size="icon-sm"
                        aria-label="Desativar"
                        onClick={() => handleDeactivate(category)}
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

      <CategoryFormDialog
        open={dialogOpen}
        onOpenChange={setDialogOpen}
        category={editingCategory}
      />
    </div>
  )
}
