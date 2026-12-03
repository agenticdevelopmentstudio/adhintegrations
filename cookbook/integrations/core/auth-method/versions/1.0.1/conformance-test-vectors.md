
| ID | Requirements | Input | Expected | Tested |
|----|-------------|-------|----------|--------|
| auth-method-001 | catalog-prefix, member-order, enumerable | Swift: `AuthMethod.allCases` without `.device`, mapped to raw values, against `catalog/providers.json`. Test `authMethodsMatchTheCatalogUnionPlusDevice` in `ProviderCatalogTests` | Equals the catalog's `authMethods`, and `AuthMethod.allCases.last` is `.device` | yes |
| auth-method-002 | catalog-prefix, member-order, device-not-in-catalog, enumerable | TypeScript: `AUTH_METHODS.filter((m) => m !== 'device')` against `catalog/providers.json`. Test `AUTH_METHODS without 'device' equals the catalog's authMethods` in `provider-catalog.test.ts` | Equals the catalog's `authMethods`; the catalog array does not contain `device` | yes |
| auth-method-003 | member-set | On each platform, TypeScript and Swift, which must both pass: `AUTH_METHODS` (TypeScript) and the raw values of `AuthMethod.allCases` (Swift) | Exactly the seven identifiers of member-order, in that order; seven elements | not yet tested |
| auth-method-004 | swift-raw-value | `AuthMethod.oauthInstance.rawValue`, `AuthMethod.githubApp.rawValue` | `"oauth_instance"`, `"github_app"` | not yet tested |
| auth-method-005 | swift-raw-value | `AuthMethod(rawValue: "plaid_link")` | `.plaidLink` | not yet tested |
| auth-method-006 | swift-raw-value | `AuthMethod(rawValue: "plaidLink")` (the case name, not the identifier) | `nil` | not yet tested |
| auth-method-007 | swift-codable-form | Encode `AuthMethod.apiKey` with `JSONEncoder` as a top-level value (fragments allowed) | The JSON string `"api_key"` | not yet tested |
| auth-method-008 | swift-unknown-decode | Decode the JSON string `"basic"` as `AuthMethod` with `JSONDecoder` | Throws `DecodingError`; no member is produced | not yet tested |
| auth-method-009 | value-semantics | `Set([AuthMethod.oauth, .oauth, .device])` | A set of two members | not yet tested |
| auth-method-010 | ts-list-readonly | TypeScript: assign `'basic'` to a variable of type `AuthMethod` | Compile error; assigning `'device'` compiles | not yet tested |
| auth-method-011 | ts-no-runtime-guard | TypeScript: `'basic' as AuthMethod` | Compiles and holds `'basic'` at runtime; no error is raised | not yet tested |
| auth-method-012 | value-semantics | TypeScript: `new Set(['oauth', 'oauth', 'device'] as AuthMethod[]).size` | `2` | not yet tested |

Vectors 003 through 012 are not yet tested: they derive from the declarations in `AuthMethod.swift` and `auth-method.ts`, and neither source has a test beside it that asserts them directly. Vector 008 relies on the standard library's `Codable` behavior for `String`-backed enums. `swift-sendable` and `no-credential-data` are checked by the compiler and by the shape of the declarations, so they have no runtime vector.

