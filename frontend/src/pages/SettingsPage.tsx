import { zodResolver } from '@hookform/resolvers/zod'
import { useEffect } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { toast } from 'sonner'
import { z } from 'zod'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Switch } from '@/components/ui/switch'
import { CompanySettingsCard } from '@/features/settings/components/CompanySettingsCard'
import { useAlertSettings, useUpdateAlertSettings } from '@/features/settings/hooks'
import { getErrorMessage } from '@/lib/api-error'

const alertSettingsSchema = z.object({
  alertEmailEnabled: z.boolean(),
  alertNotifyEmail: z.union([z.literal(''), z.string().email('Informe um e-mail válido')]),
})

type AlertSettingsFormValues = z.infer<typeof alertSettingsSchema>

export function SettingsPage() {
  const { data, isLoading } = useAlertSettings()
  const updateSettings = useUpdateAlertSettings()

  const {
    control,
    register,
    handleSubmit,
    reset,
    watch,
    formState: { errors },
  } = useForm<AlertSettingsFormValues>({
    resolver: zodResolver(alertSettingsSchema),
    defaultValues: { alertEmailEnabled: false, alertNotifyEmail: '' },
  })

  useEffect(() => {
    if (data) {
      reset({
        alertEmailEnabled: data.alert_email_enabled,
        alertNotifyEmail: data.alert_notify_email ?? '',
      })
    }
  }, [data, reset])

  const emailEnabled = watch('alertEmailEnabled')

  const onSubmit = handleSubmit((values) => {
    updateSettings.mutate(
      {
        alert_email_enabled: values.alertEmailEnabled,
        alert_notify_email: values.alertNotifyEmail || null,
      },
      {
        onSuccess: () => toast.success('Configurações salvas'),
        onError: (error) => toast.error(getErrorMessage(error)),
      },
    )
  })

  return (
    <div className="flex flex-col gap-4 p-4 sm:p-6">
      <h1 className="text-xl font-semibold">Configurações</h1>

      <div className="grid max-w-4xl grid-cols-1 items-start gap-4 lg:grid-cols-2">
        <CompanySettingsCard />

        <Card>
          <CardHeader>
            <CardTitle className="text-base font-medium">Alertas por e-mail</CardTitle>
            <CardDescription>
              Receba um e-mail quando um alerta crítico (conta vencida ou fluxo de caixa projetado
              negativo) for identificado.
            </CardDescription>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <p className="text-sm text-muted-foreground">Carregando...</p>
            ) : (
              <form onSubmit={onSubmit} className="flex flex-col gap-4">
                <div className="flex items-center justify-between">
                  <Label htmlFor="alertEmailEnabled">Ativar notificações por e-mail</Label>
                  <Controller
                    control={control}
                    name="alertEmailEnabled"
                    render={({ field }) => (
                      <Switch
                        id="alertEmailEnabled"
                        checked={field.value}
                        onCheckedChange={field.onChange}
                      />
                    )}
                  />
                </div>

                {emailEnabled && (
                  <div className="flex flex-col gap-2">
                    <Label htmlFor="alertNotifyEmail">E-mail para notificações</Label>
                    <Input id="alertNotifyEmail" type="email" {...register('alertNotifyEmail')} />
                    {errors.alertNotifyEmail && (
                      <p className="text-sm text-destructive">{errors.alertNotifyEmail.message}</p>
                    )}
                  </div>
                )}

                <Button type="submit" disabled={updateSettings.isPending} className="self-start">
                  {updateSettings.isPending ? 'Salvando...' : 'Salvar'}
                </Button>
              </form>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
