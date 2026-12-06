import { z } from 'zod'

export const inviteUserSchema = z.object({
  name: z.string().min(1, 'Informe o nome').max(120),
  email: z.string().email('Informe um e-mail válido'),
  password: z.string().min(8, 'A senha deve ter ao menos 8 caracteres').max(72),
  role: z.enum(['admin', 'financeiro', 'visualizador']),
})

export type InviteUserFormValues = z.infer<typeof inviteUserSchema>

export const profileSchema = z.object({
  name: z.string().min(1, 'Informe o nome').max(120),
  email: z.string().email('Informe um e-mail válido'),
  avatarUrl: z.union([z.literal(''), z.string().url('Informe uma URL válida').max(500)]),
})

export type ProfileFormValues = z.infer<typeof profileSchema>

export const changePasswordSchema = z
  .object({
    currentPassword: z.string().min(1, 'Informe a senha atual'),
    newPassword: z.string().min(8, 'A senha deve ter ao menos 8 caracteres').max(72),
    confirmPassword: z.string(),
  })
  .refine((v) => v.newPassword === v.confirmPassword, {
    message: 'As senhas não conferem',
    path: ['confirmPassword'],
  })

export type ChangePasswordFormValues = z.infer<typeof changePasswordSchema>
