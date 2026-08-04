import { describe, expect, it } from 'vitest'
import { loginSchema, signupSchema } from './schemas'

describe('loginSchema', () => {
  it('accepts a valid email and password', () => {
    const result = loginSchema.safeParse({ email: 'user@example.com', password: 'anything' })
    expect(result.success).toBe(true)
  })

  it('rejects an invalid email', () => {
    const result = loginSchema.safeParse({ email: 'not-an-email', password: 'anything' })
    expect(result.success).toBe(false)
  })

  it('rejects an empty password', () => {
    const result = loginSchema.safeParse({ email: 'user@example.com', password: '' })
    expect(result.success).toBe(false)
  })
})

describe('signupSchema', () => {
  const valid = {
    companyName: 'Empresa Teste',
    adminName: 'Alice',
    email: 'alice@example.com',
    password: 'senha1234',
  }

  it('accepts a fully valid payload', () => {
    expect(signupSchema.safeParse(valid).success).toBe(true)
  })

  it('rejects a password shorter than 8 characters', () => {
    const result = signupSchema.safeParse({ ...valid, password: 'short' })
    expect(result.success).toBe(false)
  })

  it('rejects a missing company name', () => {
    const result = signupSchema.safeParse({ ...valid, companyName: '' })
    expect(result.success).toBe(false)
  })
})
