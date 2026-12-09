import { describe, expect, it } from 'vitest'
import { formatCurrency, formatPercent } from './format'

// Intl uses a non-breaking space between symbol and amount.
const normalize = (s: string) => s.replace(/\s/g, ' ')

describe('formatCurrency', () => {
  it('defaults to BRL in pt-BR notation', () => {
    expect(normalize(formatCurrency('1234.5'))).toBe('R$ 1.234,50')
  })

  it('formats other currencies with their symbol', () => {
    expect(normalize(formatCurrency(10, 'USD'))).toBe('US$ 10,00')
    expect(normalize(formatCurrency(10, 'EUR'))).toBe('€ 10,00')
  })
})

describe('formatPercent', () => {
  it('uses a decimal comma and one decimal place', () => {
    expect(formatPercent(10.2)).toBe('10,2%')
    expect(formatPercent(100)).toBe('100,0%')
    expect(formatPercent(2.04)).toBe('2,0%')
  })

  it('groups thousands in pt-BR notation', () => {
    expect(formatPercent(1234.56)).toBe('1.234,6%')
  })
})
