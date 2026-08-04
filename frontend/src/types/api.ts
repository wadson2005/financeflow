export type UserRole = 'admin' | 'financeiro' | 'visualizador'

export type UserRead = {
  id: string
  tenant_id: string
  name: string
  email: string
  role: UserRole
  avatar_url: string | null
  is_active: boolean
}

export type TokenPair = {
  access_token: string
  refresh_token: string
  token_type: string
  user: UserRead
}

export type AccountType = 'checking' | 'savings' | 'cash' | 'other'

export type AccountRead = {
  id: string
  name: string
  bank_name: string | null
  type: AccountType
  initial_balance: string
  is_active: boolean
  created_at: string
}

export type CategoryType = 'income' | 'expense'

export type CategoryRead = {
  id: string
  name: string
  type: CategoryType
  parent_id: string | null
  is_active: boolean
  created_at: string
}

export type CostCenterRead = {
  id: string
  name: string
  is_active: boolean
  created_at: string
}

export type TransactionStatus = 'pending' | 'paid'

export type RecurrenceFrequency = 'weekly' | 'monthly'

export type TransactionRead = {
  id: string
  bank_account_id: string
  category_id: string
  cost_center_id: string | null
  created_by: string
  type: CategoryType
  amount: string
  description: string
  counterparty: string | null
  due_date: string
  paid_date: string | null
  status: TransactionStatus
  recurrence: RecurrenceFrequency | null
  created_at: string
}

export type TransactionListResponse = {
  items: TransactionRead[]
  total: number
  limit: number
  offset: number
}

export type DashboardSummary = {
  balance: string
  income: string
  expenses: string
  profit: string
  period_start: string
  period_end: string
}

export type CashFlowPoint = {
  date: string
  income: string
  expenses: string
  net: string
}

export type CashFlowResponse = {
  period_start: string
  period_end: string
  points: CashFlowPoint[]
}
