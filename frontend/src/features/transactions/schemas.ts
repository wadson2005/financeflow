import { z } from 'zod'

export const transactionFormSchema = z.object({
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

export const NO_COST_CENTER = '__none__'
