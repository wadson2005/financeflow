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

export type CategoryTotal = {
  category_id: string
  name: string
  total: string
}

export type CounterpartyTotal = {
  name: string
  total: string
}

export type DashboardInsights = {
  income_change_pct: string | null
  expenses_change_pct: string | null
  top_expense_category: CategoryTotal | null
  top_client: CounterpartyTotal | null
  top_supplier: CounterpartyTotal | null
  period_start: string
  period_end: string
}

export type AlertType = 'due_soon' | 'overdue' | 'negative_cash_flow' | 'unusual_expense'

export type AlertRead = {
  id: string
  type: AlertType
  reference_id: string | null
  message: string
  is_read: boolean
  created_at: string
}

export type TransactionImportError = {
  index: number
  message: string
}

export type TransactionImportResponse = {
  created: number
  errors: TransactionImportError[]
}

export type AlertSettings = {
  alert_email_enabled: boolean
  alert_notify_email: string | null
}

export type Currency = 'BRL' | 'USD' | 'EUR'

export type CompanySettings = {
  name: string
  currency: Currency
  fiscal_year_start_month: number
}

export type CategoryBreakdownItem = {
  category_id: string
  name: string
  total: string
}

export type CategoryBreakdown = {
  income: CategoryBreakdownItem[]
  expenses: CategoryBreakdownItem[]
  period_start: string
  period_end: string
}
