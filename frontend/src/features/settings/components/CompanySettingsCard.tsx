import { zodResolver } from '@hookform/resolvers/zod'
import { useEffect } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { toast } from 'sonner'
import { z } from 'zod'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { getErrorMessage } from '@/lib/api-error'
import { currencyLabels } from '@/lib/format'
import type { Currency } from '@/types/api'
import { useCompanySettings, useUpdateCompanySettings } from '../hooks'

const MONTHS = [
  'Janeiro',
  'Fevereiro',
  'Março',
  'Abril',
  'Maio',
  'Junho',
  'Julho',
  'Agosto',
  'Setembro',
  'Outubro',
  'Novembro',
  'Dezembro',
]

const companySchema = z.object({
  name: z.string().trim().min(1, 'Informe o nome da empresa').max(120),
  currency: z.enum(['BRL', 'USD', 'EUR']),
  fiscalYearStartMonth: z.string(),
})

type CompanyFormValues = z.infer<typeof companySchema>

export function CompanySettingsCard() {
  const { data, isLoading } = useCompanySettings()
  const updateCompany = useUpdateCompanySettings()

  const {
    control,
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<CompanyFormValues>({
    resolver: zodResolver(companySchema),
    defaultValues: { name: '', currency: 'BRL', fiscalYearStartMonth: '1' },
  })

  useEffect(() => {
    if (data) {
      reset({
        name: data.name,
        currency: data.currency,
        fiscalYearStartMonth: String(data.fiscal_year_start_month),
      })
    }
  }, [data, reset])

  const onSubmit = handleSubmit((values) => {
    updateCompany.mutate(
      {
        name: values.name,
        currency: values.currency,
        fiscal_year_start_month: Number(values.fiscalYearStartMonth),
      },
      {
        onSuccess: () => toast.success('Dados da empresa salvos'),
        onError: (error) => toast.error(getErrorMessage(error)),
      },
    )
  })

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base font-medium">Empresa</CardTitle>
        <CardDescription>Nome, moeda usada nos valores e início do ano fiscal.</CardDescription>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Carregando...</p>
        ) : (
          <form onSubmit={onSubmit} className="flex flex-col gap-4">
            <div className="flex flex-col gap-2">
              <Label htmlFor="companyName">Nome da empresa</Label>
              <Input id="companyName" autoComplete="organization" {...register('name')} />
              {errors.name && <p className="text-sm text-destructive">{errors.name.message}</p>}
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div className="flex flex-col gap-2">
                <Label>Moeda</Label>
                <Controller
                  control={control}
                  name="currency"
                  render={({ field }) => (
                    <Select
                      value={field.value}
                      onValueChange={(value) => value && field.onChange(value as Currency)}
                    >
                      <SelectTrigger className="w-full">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {Object.entries(currencyLabels).map(([value, label]) => (
                          <SelectItem key={value} value={value}>
                            {label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  )}
                />
              </div>

              <div className="flex flex-col gap-2">
                <Label>Início do ano fiscal</Label>
                <Controller
                  control={control}
                  name="fiscalYearStartMonth"
                  render={({ field }) => (
                    <Select
                      value={field.value}
                      onValueChange={(value) => value && field.onChange(value)}
                    >
                      <SelectTrigger className="w-full">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {MONTHS.map((label, index) => (
                          <SelectItem key={label} value={String(index + 1)}>
                            {label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  )}
                />
              </div>
            </div>

            <Button type="submit" disabled={updateCompany.isPending} className="self-start">
              {updateCompany.isPending ? 'Salvando...' : 'Salvar'}
            </Button>
          </form>
        )}
      </CardContent>
    </Card>
  )
}
