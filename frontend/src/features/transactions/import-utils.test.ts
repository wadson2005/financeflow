import { describe, expect, it } from 'vitest'
import { resolveRow } from './import-utils'
import type { CategoryRead } from '@/types/api'

const categories: CategoryRead[] = [
  {
    id: 'cat-1',
    name: 'Aluguel',
    type: 'expense',
    parent_id: null,
    is_active: true,
    created_at: '2026-01-01T00:00:00Z',
  },
]

const headers = ['descricao', 'valor', 'vencimento', 'categoria', 'status']
const mapping = {
  description: 'descricao',
  amount: 'valor',
  due_date: 'vencimento',
  category: 'categoria',
  status: 'status',
}

describe('resolveRow', () => {
  it('resolves a valid row, deriving type from the matched category', () => {
    const row = ['Aluguel de agosto', '1500,00', '10/08/2026', 'Aluguel', 'pago']
    const result = resolveRow(row, headers, mapping, categories, 'acc-1')

    expect(result.ok).toBe(true)
    if (result.ok) {
      expect(result.payload.type).toBe('expense')
      expect(result.payload.amount).toBe('1500.00')
      expect(result.payload.due_date).toBe('2026-08-10')
      expect(result.payload.status).toBe('paid')
    }
  })

  it('accepts ISO dates and BR thousands-separated amounts', () => {
    const row = ['Aluguel', '1.500,00', '2026-08-10', 'Aluguel', '']
    const result = resolveRow(row, headers, mapping, categories, 'acc-1')

    expect(result.ok).toBe(true)
    if (result.ok) {
      expect(result.payload.amount).toBe('1500.00')
      expect(result.payload.due_date).toBe('2026-08-10')
      expect(result.payload.status).toBe('pending')
    }
  })

  it('rejects an unmatched category', () => {
    const row = ['x', '100', '2026-08-10', 'Categoria Inexistente', '']
    const result = resolveRow(row, headers, mapping, categories, 'acc-1')
    expect(result.ok).toBe(false)
  })

  it('rejects a non-positive amount', () => {
    const row = ['x', '0', '2026-08-10', 'Aluguel', '']
    const result = resolveRow(row, headers, mapping, categories, 'acc-1')
    expect(result.ok).toBe(false)
  })

  it('rejects an unparseable date', () => {
    const row = ['x', '100', 'not-a-date', 'Aluguel', '']
    const result = resolveRow(row, headers, mapping, categories, 'acc-1')
    expect(result.ok).toBe(false)
  })
})
