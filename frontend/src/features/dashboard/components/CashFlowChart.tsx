import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { useFormatCurrency } from '@/features/settings/hooks'
import type { CashFlowPoint } from '@/types/api'

function formatDateLabel(iso: string) {
  const [, month, day] = iso.split('-')
  return `${day}/${month}`
}

function CashFlowTooltip({
  active,
  payload,
  label,
}: {
  active?: boolean
  payload?: { name: string; value: number; color: string }[]
  label?: string
}) {
  const formatCurrency = useFormatCurrency()
  if (!active || !payload?.length) return null

  return (
    <div className="rounded-lg border bg-popover px-3 py-2 text-sm text-popover-foreground shadow-md">
      <p className="mb-1 font-medium">{label ? formatDateLabel(label) : ''}</p>
      {payload.map((entry) => (
        <div key={entry.name} className="flex items-center gap-2">
          <span
            className="inline-block h-0.5 w-3 shrink-0"
            style={{ backgroundColor: entry.color }}
          />
          <span className="text-muted-foreground">{entry.name}</span>
          <span className="ml-auto font-medium tabular-nums">
            {formatCurrency(entry.value)}
          </span>
        </div>
      ))}
    </div>
  )
}

export function CashFlowChart({ points }: { points: CashFlowPoint[] }) {
  const formatCurrency = useFormatCurrency()
  const data = points.map((p) => ({
    date: p.date,
    Receitas: Number(p.income),
    Despesas: Number(p.expenses),
  }))

  if (data.length === 0) {
    return (
      <div className="flex h-64 items-center justify-center text-sm text-muted-foreground">
        Nenhum lançamento no período selecionado.
      </div>
    )
  }

  return (
    <ResponsiveContainer width="100%" height={280}>
      <AreaChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke="var(--color-border)" />
        <XAxis
          dataKey="date"
          tickFormatter={formatDateLabel}
          tick={{ fill: 'var(--color-muted-foreground)', fontSize: 12 }}
          axisLine={{ stroke: 'var(--color-border)' }}
          tickLine={false}
        />
        <YAxis
          tickFormatter={(v: number) => formatCurrency(v)}
          tick={{ fill: 'var(--color-muted-foreground)', fontSize: 12 }}
          axisLine={false}
          tickLine={false}
          width={90}
        />
        <Tooltip content={<CashFlowTooltip />} cursor={{ stroke: 'var(--color-border)' }} />
        <Legend
          formatter={(value) => <span className="text-sm text-foreground">{value}</span>}
        />
        <Area
          type="monotone"
          dataKey="Receitas"
          stroke="var(--color-chart-1)"
          strokeWidth={2}
          fill="var(--color-chart-1)"
          fillOpacity={0.1}
          dot={false}
        />
        <Area
          type="monotone"
          dataKey="Despesas"
          stroke="var(--color-chart-2)"
          strokeWidth={2}
          fill="var(--color-chart-2)"
          fillOpacity={0.1}
          dot={false}
        />
      </AreaChart>
    </ResponsiveContainer>
  )
}
