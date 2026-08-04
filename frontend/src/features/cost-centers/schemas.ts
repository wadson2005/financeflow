import { z } from 'zod'

export const costCenterFormSchema = z.object({
  name: z.string().min(1, 'Informe o nome do centro de custo').max(120),
})

export type CostCenterFormValues = z.infer<typeof costCenterFormSchema>
