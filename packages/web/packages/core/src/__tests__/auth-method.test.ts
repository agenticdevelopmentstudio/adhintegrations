import { describe, expect, it } from 'vitest'
import { AUTH_METHODS, type AuthMethod } from '../index'

// The auth-method recipe's TypeScript vectors (auth-method-003, 010, 011, 012).
describe('AuthMethod', () => {
  it('AUTH_METHODS is the seven identifiers, in order (auth-method-003)', () => {
    expect(AUTH_METHODS).toStrictEqual([
      'oauth',
      'oauth_instance',
      'plaid_link',
      'api_key',
      'app_password',
      'github_app',
      'device',
    ])
  })

  it('accepts a listed identifier and rejects an unlisted one at compile time (auth-method-010)', () => {
    const listed: AuthMethod = 'device'
    // @ts-expect-error 'basic' is not an AuthMethod; `pnpm lint` fails if this line compiles.
    const unlisted: AuthMethod = 'basic'
    expect(listed).toBe('device')
    expect(unlisted).toBe('basic')
  })

  it('has no runtime guard: a cast holds any string (auth-method-011)', () => {
    const cast = 'basic' as AuthMethod
    expect(cast).toBe('basic')
  })

  it('equal members collapse in a Set (auth-method-012)', () => {
    expect(new Set(['oauth', 'oauth', 'device'] as AuthMethod[]).size).toBe(2)
  })
})
