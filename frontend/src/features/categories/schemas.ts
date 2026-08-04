import { z } from 'zod'

export const categoryFormSchema = z.object({
  name: z.string().min(1, 'Informe o nome da categoria').max(120),
  type: z.enum(['income', 'expense']),
  parentId: z.string().optional(),
})

export type CategoryFormValues = z.infer<typeof categoryFormSchema>

export const categoryTypeLabels: Record<CategoryFormValues['type'], string> = {
  income: 'Receita',
  expense: 'Despesa',
}

export const NO_PARENT = '__none__'
