import { z } from 'zod'

export const loginSchema = z.object({
  email: z.string().email('Informe um e-mail válido'),
  password: z.string().min(1, 'Informe sua senha'),
})

export type LoginFormValues = z.infer<typeof loginSchema>

export const signupSchema = z.object({
  companyName: z.string().min(1, 'Informe o nome da empresa').max(120),
  adminName: z.string().min(1, 'Informe seu nome').max(120),
  email: z.string().email('Informe um e-mail válido'),
  password: z.string().min(8, 'A senha deve ter ao menos 8 caracteres').max(72),
})

export type SignupFormValues = z.infer<typeof signupSchema>
