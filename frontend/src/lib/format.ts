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
