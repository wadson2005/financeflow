import type { CategoryRead } from '@/types/api'
import type { TransactionPayload } from './api'

export const REQUIRED_FIELDS = ['description', 'amount', 'due_date', 'category'] as const
export const OPTIONAL_FIELDS = ['counterparty', 'status'] as const

export type MappableField = (typeof REQUIRED_FIELDS)[number] | (typeof OPTIONAL_FIELDS)[number]

export const fieldLabels: Record<MappableField, string> = {
  description: 'Descrição',
  amount: 'Valor',
  due_date: 'Data de vencimento',
  category: 'Categoria',
  counterparty: 'Cliente/Fornecedor',
  status: 'Status',
}

export type FieldMapping = Partial<Record<MappableField, string>>

export const NO_COLUMN = '__none__'

export type ResolvedRow =
  | { ok: true; payload: TransactionPayload }
  | { ok: false; error: string }

function normalizeDate(raw: string | undefined): string | null {
  if (!raw) return null
  const value = raw.trim()
  if (/^\d{4}-\d{2}-\d{2}$/.test(value)) return value
  const brMatch = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec(value)
  if (brMatch) {
    const [, day, month, year] = brMatch
    return `${year}-${month}-${day}`
  }
  return null
}

/** Accepts "1500.00", "1500,00", and "1.500,00" (BR thousands separator). */
function parseAmount(raw: string | undefined): number | null {
  if (!raw) return null
  const value = raw.trim()
  const hasComma = value.includes(',')
  const hasDot = value.includes('.')

  let normalized: string
  if (hasComma && hasDot) {
    normalized = value.replace(/\./g, '').replace(',', '.')
  } else if (hasComma) {
    normalized = value.replace(',', '.')
  } else {
    normalized = value
  }

  const parsed = Number(normalized)
  return Number.isFinite(parsed) ? parsed : null
}

function normalizeStatus(raw: string | undefined): 'pending' | 'paid' {
  const value = (raw ?? '').trim().toLowerCase()
  return value === 'pago' || value === 'paid' ? 'paid' : 'pending'
}

function getField(
  row: string[],
  headers: string[],
  mapping: FieldMapping,
  field: MappableField,
): string | undefined {
  const header = mapping[field]
  if (!header || header === NO_COLUMN) return undefined
  const index = headers.indexOf(header)
  return index >= 0 ? row[index]?.trim() : undefined
}

export function resolveRow(
  row: string[],
  headers: string[],
  mapping: FieldMapping,
  categories: CategoryRead[],
  bankAccountId: string,
): ResolvedRow {
  const description = getField(row, headers, mapping, 'description')
  if (!description) {
    return { ok: false, error: 'Descrição vazia' }
  }

  const amountRaw = getField(row, headers, mapping, 'amount')
  const normalizedAmount = parseAmount(amountRaw)
  if (normalizedAmount === null || normalizedAmount <= 0) {
    return { ok: false, error: `Valor inválido: "${amountRaw ?? ''}"` }
  }

  const dueDate = normalizeDate(getField(row, headers, mapping, 'due_date'))
  if (!dueDate) {
    return { ok: false, error: 'Data de vencimento inválida (use AAAA-MM-DD ou DD/MM/AAAA)' }
  }

  const categoryName = getField(row, headers, mapping, 'category')
  const category = categories.find(
    (c) => c.name.toLowerCase() === (categoryName ?? '').toLowerCase(),
  )
  if (!category) {
    return { ok: false, error: `Categoria "${categoryName ?? ''}" não encontrada` }
  }

  const counterparty = getField(row, headers, mapping, 'counterparty')
  const status = normalizeStatus(getField(row, headers, mapping, 'status'))

  return {
    ok: true,
    payload: {
      bank_account_id: bankAccountId,
      category_id: category.id,
      type: category.type,
      amount: normalizedAmount.toFixed(2),
      description,
      counterparty: counterparty || null,
      due_date: dueDate,
      status,
    },
  }
}

export function downloadCsvTemplate() {
  const header = 'descricao,valor,vencimento,categoria,cliente_fornecedor,status'
  const example = 'Aluguel do escritório,1500.00,2026-08-10,Aluguel,Imobiliária XYZ,pendente'
  const content = `${header}\n${example}\n`
  const blob = new Blob([content], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = 'modelo-importacao-financeflow.csv'
  link.click()
  URL.revokeObjectURL(url)
}
