import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { useNavigate } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { getErrorMessage } from '@/lib/api-error'
import { useSignup } from '../hooks'
import { signupSchema, type SignupFormValues } from '../schemas'

export function SignupForm() {
  const navigate = useNavigate()
  const signup = useSignup()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<SignupFormValues>({ resolver: zodResolver(signupSchema) })

  const onSubmit = handleSubmit((values) => {
    signup.mutate(values, { onSuccess: () => navigate('/', { replace: true }) })
  })

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-4">
      <div className="flex flex-col gap-2">
        <Label htmlFor="companyName">Nome da empresa</Label>
        <Input id="companyName" autoComplete="organization" {...register('companyName')} />
        {errors.companyName && (
          <p className="text-sm text-destructive">{errors.companyName.message}</p>
        )}
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="adminName">Seu nome</Label>
        <Input id="adminName" autoComplete="name" {...register('adminName')} />
        {errors.adminName && (
          <p className="text-sm text-destructive">{errors.adminName.message}</p>
        )}
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="email">E-mail</Label>
        <Input id="email" type="email" autoComplete="email" {...register('email')} />
        {errors.email && <p className="text-sm text-destructive">{errors.email.message}</p>}
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="password">Senha</Label>
        <Input
          id="password"
          type="password"
          autoComplete="new-password"
          {...register('password')}
        />
        {errors.password && (
          <p className="text-sm text-destructive">{errors.password.message}</p>
        )}
      </div>

      {signup.isError && (
        <p className="text-sm text-destructive">{getErrorMessage(signup.error)}</p>
      )}

      <Button type="submit" disabled={signup.isPending} className="mt-2">
        {signup.isPending ? 'Criando conta...' : 'Criar conta'}
      </Button>
    </form>
  )
}
