import { zodResolver } from '@hookform/resolvers/zod'
import { isAxiosError } from 'axios'
import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { useUpdateProfile } from '@/features/users/hooks'
import {
  changePasswordSchema,
  profileSchema,
  type ChangePasswordFormValues,
  type ProfileFormValues,
} from '@/features/users/schemas'
import { getErrorMessage } from '@/lib/api-error'
import { initials } from '@/lib/initials'
import { roleLabels } from '@/lib/roles'
import { useSession } from '@/lib/use-session'

function profileErrorMessage(error: unknown): string {
  if (isAxiosError(error)) {
    if (error.response?.status === 400) return 'Senha atual incorreta'
    if (error.response?.status === 409) return 'Este e-mail já está em uso'
  }
  return getErrorMessage(error)
}

function ProfileForm() {
  const { user } = useSession()
  const updateProfile = useUpdateProfile()
  const [currentPassword, setCurrentPassword] = useState('')

  const {
    register,
    handleSubmit,
    reset,
    watch,
    formState: { errors },
  } = useForm<ProfileFormValues>({
    resolver: zodResolver(profileSchema),
    defaultValues: { name: '', email: '', avatarUrl: '' },
  })

  useEffect(() => {
    if (user) {
      reset({ name: user.name, email: user.email, avatarUrl: user.avatar_url ?? '' })
    }
  }, [user, reset])

  const emailChanged = Boolean(user) && watch('email').toLowerCase() !== user?.email.toLowerCase()
  const avatarPreview = watch('avatarUrl')

  const onSubmit = handleSubmit((values) => {
    updateProfile.mutate(
      {
        name: values.name,
        avatar_url: values.avatarUrl || null,
        ...(emailChanged ? { email: values.email, current_password: currentPassword } : {}),
      },
      {
        onSuccess: () => {
          setCurrentPassword('')
          toast.success('Perfil atualizado')
        },
        onError: (error) => toast.error(profileErrorMessage(error)),
      },
    )
  })

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-4">
      <div className="flex items-center gap-3">
        <Avatar className="size-12">
          {avatarPreview && <AvatarImage src={avatarPreview} alt="" />}
          <AvatarFallback>{user ? initials(user.name) : '?'}</AvatarFallback>
        </Avatar>
        <div className="text-sm">
          <p className="font-medium">{user?.name}</p>
          <p className="text-muted-foreground">{user ? roleLabels[user.role] : ''}</p>
        </div>
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="name">Nome</Label>
        <Input id="name" autoComplete="name" {...register('name')} />
        {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor="email">E-mail</Label>
        <Input id="email" type="email" autoComplete="email" {...register('email')} />
        {errors.email && <p className="text-sm text-destructive">{errors.email.message}</p>}
      </div>

      {emailChanged && (
        <div className="flex flex-col gap-2">
          <Label htmlFor="emailCurrentPassword">Senha atual (para confirmar o novo e-mail)</Label>
          <Input
            id="emailCurrentPassword"
            type="password"
            autoComplete="current-password"
            value={currentPassword}
            onChange={(e) => setCurrentPassword(e.target.value)}
            required
          />
        </div>
      )}

      <div className="flex flex-col gap-2">
        <Label htmlFor="avatarUrl">URL da foto (opcional)</Label>
        <Input id="avatarUrl" type="url" placeholder="https://..." {...register('avatarUrl')} />
        {errors.avatarUrl && (
          <p className="text-sm text-destructive">{errors.avatarUrl.message}</p>
        )}
      </div>

      <Button type="submit" disabled={updateProfile.isPending} className="self-start">
        {updateProfile.isPending ? 'Salvando...' : 'Salvar'}
      </Button>
    </form>
  )
}

function ChangePasswordForm() {
  const updateProfile = useUpdateProfile()
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<ChangePasswordFormValues>({
    resolver: zodResolver(changePasswordSchema),
    defaultValues: { currentPassword: '', newPassword: '', confirmPassword: '' },
  })

  const onSubmit = handleSubmit((values) => {
    updateProfile.mutate(
      { password: values.newPassword, current_password: values.currentPassword },
      {
        onSuccess: () => {
          reset()
          toast.success('Senha alterada')
        },
        onError: (error) => toast.error(profileErrorMessage(error)),
      },
    )
  })

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-4">
      <div className="flex flex-col gap-2">
        <Label htmlFor="currentPassword">Senha atual</Label>
        <Input
          id="currentPassword"
          type="password"
          autoComplete="current-password"
          {...register('currentPassword')}
        />
        {errors.currentPassword && (
          <p className="text-sm text-destructive">{errors.currentPassword.message}</p>
        )}
      </div>
      <div className="flex flex-col gap-2">
        <Label htmlFor="newPassword">Nova senha</Label>
        <Input
          id="newPassword"
          type="password"
          autoComplete="new-password"
          {...register('newPassword')}
        />
        {errors.newPassword && (
          <p className="text-sm text-destructive">{errors.newPassword.message}</p>
        )}
      </div>
      <div className="flex flex-col gap-2">
        <Label htmlFor="confirmPassword">Confirmar nova senha</Label>
        <Input
          id="confirmPassword"
          type="password"
          autoComplete="new-password"
          {...register('confirmPassword')}
        />
        {errors.confirmPassword && (
          <p className="text-sm text-destructive">{errors.confirmPassword.message}</p>
        )}
      </div>
      <Button type="submit" disabled={updateProfile.isPending} className="self-start">
        {updateProfile.isPending ? 'Salvando...' : 'Alterar senha'}
      </Button>
    </form>
  )
}

export function ProfilePage() {
  return (
    <div className="flex flex-col gap-4 p-4 sm:p-6">
      <h1 className="text-xl font-semibold">Meu perfil</h1>

      <div className="grid max-w-4xl grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-medium">Dados pessoais</CardTitle>
          </CardHeader>
          <CardContent>
            <ProfileForm />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base font-medium">Senha</CardTitle>
            <CardDescription>Use ao menos 8 caracteres.</CardDescription>
          </CardHeader>
          <CardContent>
            <ChangePasswordForm />
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
