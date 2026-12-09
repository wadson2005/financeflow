import type { Currency } from '@/types/api'

export const currencyLabels: Record<Currency, string> = {
  BRL: 'Real (R$)',
  USD: 'Dólar americano (US$)',
  EUR: 'Euro (€)',
}

/** Formats an amount (API decimals arrive as strings) in the company's currency. */
export function formatCurrency(value: string | number, currency: Currency = 'BRL'): string {
  return Number(value).toLocaleString('pt-BR', { style: 'currency', currency })
}

/** Formats a percentage in pt-BR notation with one decimal place: 10.2 → "10,2%". */
export function formatPercent(value: number): string {
  return `${value.toLocaleString('pt-BR', { minimumFractionDigits: 1, maximumFractionDigits: 1 })}%`
}
