import { z } from 'zod'

export const inviteUserSchema = z.object({
  name: z.string().min(1, 'Informe o nome').max(120),
  email: z.string().email('Informe um e-mail válido'),
  password: z.string().min(8, 'A senha deve ter ao menos 8 caracteres').max(72),
  role: z.enum(['admin', 'financeiro', 'visualizador']),
})

export type InviteUserFormValues = z.infer<typeof inviteUserSchema>
