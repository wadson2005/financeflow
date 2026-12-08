import { describe, expect, it } from 'vitest'
import { changePasswordSchema, profileSchema } from './schemas'

describe('profileSchema', () => {
  it('accepts an empty avatar URL', () => {
    const result = profileSchema.safeParse({ name: 'Ana', email: 'ana@example.com', avatarUrl: '' })
    expect(result.success).toBe(true)
  })

  it('rejects an invalid avatar URL', () => {
    const result = profileSchema.safeParse({
      name: 'Ana',
      email: 'ana@example.com',
      avatarUrl: 'não é url',
    })
    expect(result.success).toBe(false)
  })
})

describe('changePasswordSchema', () => {
  it('requires the confirmation to match', () => {
    const result = changePasswordSchema.safeParse({
      currentPassword: 'senha1234',
      newPassword: 'nova-senha-1',
      confirmPassword: 'outra-senha',
    })
    expect(result.success).toBe(false)
    expect(result.error?.issues[0]?.path).toEqual(['confirmPassword'])
  })

  it('accepts a valid change', () => {
    const result = changePasswordSchema.safeParse({
      currentPassword: 'senha1234',
      newPassword: 'nova-senha-1',
      confirmPassword: 'nova-senha-1',
    })
    expect(result.success).toBe(true)
  })
})
