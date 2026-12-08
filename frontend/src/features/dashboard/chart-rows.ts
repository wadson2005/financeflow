import type { CategoryBreakdownItem } from '@/types/api'

const MAX_BARS = 8

/** Top categories by total, with the remainder folded into a single "Outras" bar. */
export function toChartRows(items: CategoryBreakdownItem[], maxBars = MAX_BARS) {
  const rows = items.map((item) => ({ name: item.name, total: Number(item.total) }))
  if (rows.length <= maxBars) return rows
  const head = rows.slice(0, maxBars - 1)
  const rest = rows.slice(maxBars - 1).reduce((sum, row) => sum + row.total, 0)
  return [...head, { name: 'Outras', total: rest }]
}
