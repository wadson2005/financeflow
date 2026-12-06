export type PeriodPreset = 'this-month' | 'last-month' | 'last-3-months'

export const periodPresetLabels: Record<PeriodPreset, string> = {
  'this-month': 'Este mês',
  'last-month': 'Mês passado',
  'last-3-months': 'Últimos 3 meses',
}

/** YYYY-MM-DD in the browser's local time (toISOString would shift to UTC). */
function toISODate(d: Date): string {
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${month}-${day}`
}

export function todayIso(): string {
  return toISODate(new Date())
}

export function getPeriodRange(preset: PeriodPreset): { dateFrom: string; dateTo: string } {
  const now = new Date()
  const year = now.getFullYear()
  const month = now.getMonth()

  switch (preset) {
    case 'this-month':
      return {
        dateFrom: toISODate(new Date(year, month, 1)),
        dateTo: toISODate(new Date(year, month + 1, 0)),
      }
    case 'last-month':
      return {
        dateFrom: toISODate(new Date(year, month - 1, 1)),
        dateTo: toISODate(new Date(year, month, 0)),
      }
    case 'last-3-months':
      return {
        dateFrom: toISODate(new Date(year, month - 2, 1)),
        dateTo: toISODate(new Date(year, month + 1, 0)),
      }
  }
}
