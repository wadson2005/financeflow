import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { AlertsPanel } from '@/features/alerts/components/AlertsPanel'
import { CashFlowChart } from '@/features/dashboard/components/CashFlowChart'
import { CategoryBreakdownChart } from '@/features/dashboard/components/CategoryBreakdownChart'
import { InsightsPanel } from '@/features/dashboard/components/InsightsPanel'
import { useCashFlow, useDashboardSummary } from '@/features/dashboard/hooks'
import { useFormatCurrency } from '@/features/settings/hooks'
import { getPeriodRange, periodPresetLabels, type PeriodPreset } from '@/lib/date-periods'

function StatTile({ label, value }: { label: string; value: string }) {
  return (
    <Card>
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-normal text-muted-foreground">{label}</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-2xl font-semibold tabular-nums">{value}</p>
      </CardContent>
    </Card>
  )
}

export function DashboardPage() {
  const [preset, setPreset] = useState<PeriodPreset>('this-month')
  const formatCurrency = useFormatCurrency()
  const { dateFrom, dateTo } = getPeriodRange(preset)
  const params = { date_from: dateFrom, date_to: dateTo }

  const { data: summary, isLoading: summaryLoading } = useDashboardSummary(params)
  const { data: cashFlow, isLoading: cashFlowLoading } = useCashFlow(params)

  return (
    <div className="flex flex-col gap-4 p-4 sm:p-6">
      <div className="flex items-center justify-between gap-2">
        <h1 className="text-xl font-semibold">Dashboard</h1>
        <Select value={preset} onValueChange={(value) => value && setPreset(value as PeriodPreset)}>
          <SelectTrigger size="sm" className="w-40">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {Object.entries(periodPresetLabels).map(([value, label]) => (
              <SelectItem key={value} value={value}>
                {label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatTile
          label="Saldo atual"
          value={summaryLoading || !summary ? '—' : formatCurrency(summary.balance)}
        />
        <StatTile
          label="Receitas do período"
          value={summaryLoading || !summary ? '—' : formatCurrency(summary.income)}
        />
        <StatTile
          label="Despesas do período"
          value={summaryLoading || !summary ? '—' : formatCurrency(summary.expenses)}
        />
        <StatTile
          label="Lucro do período"
          value={summaryLoading || !summary ? '—' : formatCurrency(summary.profit)}
        />
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-base font-medium">Fluxo de caixa</CardTitle>
          </CardHeader>
          <CardContent>
            {cashFlowLoading || !cashFlow ? (
              <div className="flex h-64 items-center justify-center text-sm text-muted-foreground">
                Carregando...
              </div>
            ) : (
              <CashFlowChart points={cashFlow.points} />
            )}
          </CardContent>
        </Card>

        <div className="flex flex-col gap-4">
          <InsightsPanel params={params} />
          <AlertsPanel />
        </div>
      </div>

      <CategoryBreakdownChart params={params} />
    </div>
  )
}
