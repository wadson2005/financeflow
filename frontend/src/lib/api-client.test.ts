import MockAdapter from 'axios-mock-adapter'
import { beforeEach, describe, expect, it } from 'vitest'
import { apiClient, refreshClient } from './api-client'
import { clearSession, getAccessToken, setSession } from './auth-session'
import type { TokenPair } from '@/types/api'

const user: TokenPair['user'] = {
  id: 'user-1',
  tenant_id: 'tenant-1',
  name: 'Alice',
  email: 'alice@example.com',
  role: 'admin',
  avatar_url: null,
  is_active: true,
}

describe('apiClient refresh interceptor', () => {
  let apiMock: MockAdapter
  let refreshMock: MockAdapter

  beforeEach(() => {
    apiMock = new MockAdapter(apiClient)
    refreshMock = new MockAdapter(refreshClient)
    clearSession()
  })

  it('refreshes the access token on a 401 and retries the original request', async () => {
    setSession({
      access_token: 'expired-token',
      refresh_token: 'valid-refresh-token',
      token_type: 'bearer',
      user,
    })

    let callCount = 0
    apiMock.onGet('/accounts').reply(() => {
      callCount += 1
      return callCount === 1 ? [401, { detail: 'Invalid or expired token' }] : [200, []]
    })
    refreshMock.onPost('/auth/refresh').reply(200, {
      access_token: 'new-token',
      refresh_token: 'new-refresh-token',
      token_type: 'bearer',
      user,
    } satisfies TokenPair)

    const response = await apiClient.get('/accounts')

    expect(response.status).toBe(200)
    expect(callCount).toBe(2)
    expect(getAccessToken()).toBe('new-token')
  })

  it('clears the session when the refresh token is also rejected', async () => {
    setSession({
      access_token: 'expired-token',
      refresh_token: 'stale-refresh-token',
      token_type: 'bearer',
      user,
    })

    apiMock.onGet('/accounts').reply(401, { detail: 'Invalid or expired token' })
    refreshMock.onPost('/auth/refresh').reply(401, { detail: 'Invalid refresh token' })

    await expect(apiClient.get('/accounts')).rejects.toBeTruthy()
    expect(getAccessToken()).toBeNull()
  })

  it('does not attempt to refresh on 401s from auth endpoints themselves', async () => {
    apiMock.onPost('/auth/login').reply(401, { detail: 'Invalid email or password' })

    await expect(
      apiClient.post('/auth/login', { email: 'a@a.com', password: 'wrong' }),
    ).rejects.toBeTruthy()
    expect(refreshMock.history.post.length).toBe(0)
  })
})
