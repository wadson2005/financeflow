import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useFormatCurrency } from '@/features/settings/hooks'
import type { DashboardParams } from '../api'
import { useCategoryBreakdown } from '../hooks'
import { toChartRows } from '../chart-rows'

type View = 'expenses' | 'income'

const viewLabels: Record<View, string> = { expenses: 'Despesas', income: 'Receitas' }
// Same hues as the cash-flow chart: income = chart-1, expenses = chart-2.
const viewColors: Record<View, string> = {
  income: 'var(--color-chart-1)',
  expenses: 'var(--color-chart-2)',
}

function BreakdownTooltip({
  active,
  payload,
}: {
  active?: boolean
  payload?: { payload: { name: string; total: number } }[]
}) {
  const formatCurrency = useFormatCurrency()
  const row = payload?.[0]?.payload
  if (!active || !row) return null
  return (
    <div className="rounded-lg border bg-popover px-3 py-2 text-sm text-popover-foreground shadow-md">
      <p className="font-medium">{row.name}</p>
      <p className="tabular-nums">{formatCurrency(row.total)}</p>
    </div>
  )
}

export function CategoryBreakdownChart({ params }: { params: DashboardParams }) {
  const [view, setView] = useState<View>('expenses')
  const { data, isLoading } = useCategoryBreakdown(params)
  const formatCurrency = useFormatCurrency()

  const rows = data ? toChartRows(data[view]) : []

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between gap-2 space-y-0">
        <CardTitle className="text-base font-medium">{viewLabels[view]} por categoria</CardTitle>
        <div className="flex gap-1" role="group" aria-label="Tipo">
          {(Object.keys(viewLabels) as View[]).map((key) => (
            <Button
              key={key}
              size="sm"
              variant={view === key ? 'secondary' : 'ghost'}
              aria-pressed={view === key}
              onClick={() => setView(key)}
            >
              {viewLabels[key]}
            </Button>
          ))}
        </div>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <div className="flex h-48 items-center justify-center text-sm text-muted-foreground">
            Carregando...
          </div>
        ) : rows.length === 0 ? (
          <div className="flex h-48 items-center justify-center text-sm text-muted-foreground">
            Nenhuma {view === 'expenses' ? 'despesa paga' : 'receita recebida'} no período.
          </div>
        ) : (
          <ResponsiveContainer width="100%" height={Math.max(160, rows.length * 36 + 24)}>
            <BarChart data={rows} layout="vertical" margin={{ top: 0, right: 16, left: 0, bottom: 0 }}>
              <CartesianGrid horizontal={false} stroke="var(--color-border)" />
              <XAxis
                type="number"
                tickFormatter={(v: number) => formatCurrency(v)}
                tick={{ fill: 'var(--color-muted-foreground)', fontSize: 12 }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                type="category"
                dataKey="name"
                width={120}
                tick={{ fill: 'var(--color-foreground)', fontSize: 12 }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip content={<BreakdownTooltip />} cursor={{ fill: 'var(--color-muted)' }} />
              <Bar
                dataKey="total"
                name={viewLabels[view]}
                fill={viewColors[view]}
                radius={[0, 4, 4, 0]}
                maxBarSize={24}
              />
            </BarChart>
          </ResponsiveContainer>
        )}
      </CardContent>
    </Card>
  )
}
