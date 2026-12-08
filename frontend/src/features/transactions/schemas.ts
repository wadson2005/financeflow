import { z } from 'zod'

export const NO_RECURRENCE = 'none'
/** Mirrors the backend's MAX_RECURRENCE_OCCURRENCES. */
export const MAX_RECURRENCE_OCCURRENCES = 60

export const transactionFormSchema = z
  .object({
  type: z.enum(['income', 'expense']),
  bankAccountId: z.string().min(1, 'Selecione a conta'),
  categoryId: z.string().min(1, 'Selecione a categoria'),
  costCenterId: z.string().optional(),
  amount: z
    .string()
    .min(1, 'Informe o valor')
    .refine((v) => {
      const n = Number(v.replace(',', '.'))
      return !Number.isNaN(n) && n > 0
    }, 'O valor deve ser maior que zero'),
  description: z.string().min(1, 'Informe uma descrição').max(255),
  counterparty: z.string().max(255).optional(),
  dueDate: z.string().min(1, 'Informe a data de vencimento'),
  paidDate: z.string().optional(),
  status: z.enum(['pending', 'paid']),
  recurrence: z.enum([NO_RECURRENCE, 'weekly', 'monthly']),
  recurrenceCount: z.string(),
})
.superRefine((values, ctx) => {
  if (values.recurrence === NO_RECURRENCE) return
  const count = Number(values.recurrenceCount)
  if (!Number.isInteger(count) || count < 2 || count > MAX_RECURRENCE_OCCURRENCES) {
    ctx.addIssue({
      code: 'custom',
      path: ['recurrenceCount'],
      message: `Informe de 2 a ${MAX_RECURRENCE_OCCURRENCES} ocorrências`,
    })
  }
})

export type TransactionFormValues = z.infer<typeof transactionFormSchema>

export const transactionTypeLabels: Record<'income' | 'expense', string> = {
  income: 'Receita',
  expense: 'Despesa',
}

export const transactionStatusLabels: Record<'pending' | 'paid', string> = {
  pending: 'Pendente',
  paid: 'Pago',
}

export const recurrenceLabels: Record<typeof NO_RECURRENCE | 'weekly' | 'monthly', string> = {
  none: 'Não repete',
  weekly: 'Semanal',
  monthly: 'Mensal',
}

export const NO_COST_CENTER = '__none__'
