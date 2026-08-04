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
