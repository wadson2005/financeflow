import { z } from 'zod'

export const accountFormSchema = z.object({
  name: z.string().min(1, 'Informe o nome da conta').max(120),
  bankName: z.string().max(120).optional(),
  type: z.enum(['checking', 'savings', 'cash', 'other']),
  initialBalance: z
    .string()
    .min(1, 'Informe o saldo inicial')
    .refine((v) => !Number.isNaN(Number(v.replace(',', '.'))), 'Valor inválido'),
})

export type AccountFormValues = z.infer<typeof accountFormSchema>

export const accountTypeLabels: Record<AccountFormValues['type'], string> = {
  checking: 'Conta corrente',
  savings: 'Poupança',
  cash: 'Carteira',
  other: 'Outro',
}
