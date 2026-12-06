import { describe, expect, it } from 'vitest'
import { formatCurrency } from './format'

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
