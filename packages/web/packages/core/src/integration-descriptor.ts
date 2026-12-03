import type { AuthMethod } from './auth-method'

/**
 * One integration: the catalog provider it talks to and which of the five parts it
 * has. Mirrors the Swift `IntegrationDescriptor` in `ADHIntegrationsCore`.
 */
export interface IntegrationDescriptor {
  /** Catalog provider id (adhbackend's `PROVIDER_CATALOG`), e.g. `'gmail'`. */
  provider: string
  /** The auth method(s) a connection uses. */
  connection?: { authMethods: AuthMethod[] }
  /** Where sync runs. */
  sync?: { location: 'backend' | 'device' }
  /** Ships a UI for using the data (e.g. the mail browser). */
  operationalUI?: boolean
  /** Ships a UI for connecting and configuring. */
  configurationUI?: boolean
  /** How models reach the data, e.g. MCP tool names. */
  modelAccess?: { mcpTools?: string[] }
}

/**
 * The provider ids `descriptors` name that are absent from `providerIds`, in the
 * order first seen, each once. Pure: the caller supplies the catalog's ids.
 */
export function missingProviders(
  descriptors: readonly IntegrationDescriptor[],
  providerIds: readonly string[],
): string[] {
  const known = new Set(providerIds)
  const missing: string[] = []
  for (const { provider } of descriptors) {
    if (!known.has(provider) && !missing.includes(provider)) missing.push(provider)
  }
  return missing
}
