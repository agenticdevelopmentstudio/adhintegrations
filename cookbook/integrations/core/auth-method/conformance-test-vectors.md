
| ID | Requirements | Input | Expected | Tested |
|----|-------------|-------|----------|--------|
| auth-method-001 | catalog-prefix, member-order, enumerable | Swift: `AuthMethod.allCases` without `.device`, mapped to raw values, against `catalog/providers.json`. Test `authMethodsMatchTheCatalogUnionPlusDevice` in `ProviderCatalogTests` | Equals the catalog's `authMethods`, and `AuthMethod.allCases.last` is `.device` | yes |
| auth-method-002 | catalog-prefix, member-order, device-not-in-catalog, enumerable | TypeScript: `AUTH_METHODS.filter((m) => m !== 'device')` against `catalog/providers.json`. Test `AUTH_METHODS without 'device' equals the catalog's authMethods` in `provider-catalog.test.ts` | Equals the catalog's `authMethods`; the catalog array does not contain `device` | yes |
| auth-method-003 | member-set | On each platform, TypeScript and Swift, which must both pass: `AUTH_METHODS` (TypeScript) and the raw values of `AuthMethod.allCases` (Swift). Tests `allCasesAreTheSevenIdentifiersInOrder` in `AuthMethodTests` and `AUTH_METHODS is the seven identifiers, in order (auth-method-003)` in `auth-method.test.ts` | Exactly the seven identifiers of member-order, in that order; seven elements | yes |
| auth-method-004 | swift-raw-value | `AuthMethod.oauthInstance.rawValue`, `AuthMethod.githubApp.rawValue`. Test `rawValuesAreTheWireIdentifiers` in `AuthMethodTests` | `"oauth_instance"`, `"github_app"` | yes |
| auth-method-005 | swift-raw-value | `AuthMethod(rawValue: "plaid_link")`. Test `initFromTheWireIdentifier` in `AuthMethodTests` | `.plaidLink` | yes |
| auth-method-006 | swift-raw-value | `AuthMethod(rawValue: "plaidLink")` (the case name, not the identifier). Test `initFromTheCaseNameFails` in `AuthMethodTests` | `nil` | yes |
| auth-method-007 | swift-codable-form | Encode `AuthMethod.apiKey` with `JSONEncoder` as a top-level value (fragments allowed). Test `encodesAsItsIdentifierString` in `AuthMethodTests` | The JSON string `"api_key"` | yes |
| auth-method-008 | swift-unknown-decode | Decode the JSON string `"basic"` as `AuthMethod` with `JSONDecoder`. Test `decodingAnUnknownIdentifierThrows` in `AuthMethodTests` | Throws `DecodingError`; no member is produced | yes |
| auth-method-009 | value-semantics | `Set([AuthMethod.oauth, .oauth, .device])`. Test `equalMembersCollapseInASet` in `AuthMethodTests` | A set of two members | yes |
| auth-method-010 | ts-list-readonly | TypeScript: assign `'basic'` to a variable of type `AuthMethod`. Test `accepts a listed identifier and rejects an unlisted one at compile time (auth-method-010)` in `auth-method.test.ts` | Compile error; assigning `'device'` compiles | yes |
| auth-method-011 | ts-no-runtime-guard | TypeScript: `'basic' as AuthMethod`. Test `has no runtime guard: a cast holds any string (auth-method-011)` in `auth-method.test.ts` | Compiles and holds `'basic'` at runtime; no error is raised | yes |
| auth-method-012 | value-semantics | TypeScript: `new Set(['oauth', 'oauth', 'device'] as AuthMethod[]).size`. Test `equal members collapse in a Set (auth-method-012)` in `auth-method.test.ts` | `2` | yes |

Vectors 003 through 012 are backed by `AuthMethodTests.swift` (Swift) and `auth-method.test.ts` (TypeScript); vector 010's compile error is checked by `pnpm lint` (`tsc --noEmit`), which fails if the `@ts-expect-error` line compiles. Vector 008 relies on the standard library's `Codable` behavior for `String`-backed enums. `swift-sendable` and `no-credential-data` are checked by the compiler and by the shape of the declarations, so they have no runtime vector.

