import { describe, expect, it } from 'vitest'
import { type IntegrationDescriptor, missingProviders } from '../index'

// The integration-descriptor recipe's web vectors (005, 006, 008, 011, 013, 014).
describe('IntegrationDescriptor', () => {
  it('carries every part as given (integration-descriptor-005)', () => {
    const descriptor: IntegrationDescriptor = {
      provider: 'p',
      connection: { authMethods: ['oauth'] },
      sync: { location: 'device' },
      operationalUI: true,
      configurationUI: true,
      modelAccess: { mcpTools: ['a', 'b'] },
    }
    expect(descriptor.connection?.authMethods).toStrictEqual(['oauth'])
    expect(descriptor.sync?.location).toBe('device')
    expect(descriptor.operationalUI).toBe(true)
    expect(descriptor.configurationUI).toBe(true)
    expect(descriptor.modelAccess?.mcpTools).toStrictEqual(['a', 'b'])
  })

  it('leaves unnamed parts absent (integration-descriptor-006)', () => {
    const descriptor: IntegrationDescriptor = { provider: 'p', sync: { location: 'backend' } }
    expect(descriptor.sync?.location).toBe('backend')
    expect('modelAccess' in descriptor).toBe(false)
    expect(descriptor.operationalUI).toBeUndefined()
  })

  it('an empty modelAccess declares no tools (integration-descriptor-013)', () => {
    const descriptor: IntegrationDescriptor = { provider: 'p', modelAccess: {} }
    expect(descriptor.modelAccess).toBeDefined()
    expect(descriptor.modelAccess?.mcpTools).toBeUndefined()
  })
})

describe('missingProviders', () => {
  it('returns nothing when every provider is known (integration-descriptor-008)', () => {
    expect(missingProviders([{ provider: 'gmail' }], ['gmail', 'x'])).toStrictEqual([])
  })

  it('returns nothing for no descriptors (integration-descriptor-011)', () => {
    expect(missingProviders([], ['gmail'])).toStrictEqual([])
  })

  it('with no ids, reports every provider once, in order first seen (integration-descriptor-014)', () => {
    expect(
      missingProviders([{ provider: 'b' }, { provider: 'a' }, { provider: 'b' }], []),
    ).toStrictEqual(['b', 'a'])
  })
})
