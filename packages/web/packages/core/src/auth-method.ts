/**
 * How an integration's connection is authorized.
 *
 * The first six copy adhbackend's `AuthMethod` union
 * (`src/adh/src/integration/types.ts`), in its order; `catalog/providers.json`
 * records that union and the provider-catalog test checks this list against it.
 * `device` is added here for integrations that need no hub credential.
 */
export const AUTH_METHODS = [
  'oauth',
  'oauth_instance',
  'plaid_link',
  'api_key',
  'app_password',
  'github_app',
  'device',
] as const

export type AuthMethod = (typeof AUTH_METHODS)[number]
