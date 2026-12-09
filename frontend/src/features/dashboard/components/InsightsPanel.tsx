import { ArrowDown, ArrowUp } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { cn } from '@/lib/utils'
import { useFormatCurrency } from '@/features/settings/hooks'
import { formatPercent } from '@/lib/format'
import type { DashboardParams } from '../api'
import { useInsights } from '../hooks'

function ChangeIndicator({ pct, goodWhenUp }: { pct: string | null; goodWhenUp: boolean }) {
  if (pct === null) {
    return <span className="text-sm text-muted-foreground">—</span>
  }
  const value = Number(pct)
  const isUp = value >= 0
  const isGood = isUp === goodWhenUp
  const Icon = isUp ? ArrowUp : ArrowDown

  return (
    <span
      className={cn(
        'inline-flex items-center gap-0.5 text-sm font-medium',
        isGood ? 'text-success' : 'text-destructive',
      )}
    >
      <Icon className="size-3.5" aria-hidden="true" />
      <span className="sr-only">{isUp ? 'Alta de ' : 'Queda de '}</span>
      {formatPercent(Math.abs(value))}
    </span>
  )
}

function InsightRow({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-sm text-muted-foreground">{label}</p>
      <p className="font-medium">{value}</p>
    </div>
  )
}

export function InsightsPanel({ params }: { params: DashboardParams }) {
  const formatCurrency = useFormatCurrency()
  const { data, isLoading } = useInsights(params)

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base font-medium">Indicadores</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {isLoading || !data ? (
          <p className="text-sm text-muted-foreground">Carregando...</p>
        ) : (
          <>
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">Receitas vs. período anterior</span>
              <ChangeIndicator pct={data.income_change_pct} goodWhenUp={true} />
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">Despesas vs. período anterior</span>
              <ChangeIndicator pct={data.expenses_change_pct} goodWhenUp={false} />
            </div>
            <div className="flex flex-col gap-3 border-t pt-3">
              <InsightRow
                label="Maior categoria de gasto"
                value={
                  data.top_expense_category
                    ? `${data.top_expense_category.name} — ${formatCurrency(data.top_expense_category.total)}`
                    : '—'
                }
              />
              <InsightRow
                label="Maior cliente"
                value={
                  data.top_client
                    ? `${data.top_client.name} — ${formatCurrency(data.top_client.total)}`
                    : '—'
                }
              />
              <InsightRow
                label="Maior fornecedor"
                value={
                  data.top_supplier
                    ? `${data.top_supplier.name} — ${formatCurrency(data.top_supplier.total)}`
                    : '—'
                }
              />
            </div>
          </>
        )}
      </CardContent>
    </Card>
  )
}
