
- **member-set**: The component MUST define exactly the seven members listed in member-order, each identified on the wire by its identifier string. Each identifier is lowercase, with words joined by underscores, exactly as written in member-order.
- **member-order**: The members MUST be ordered `oauth`, `oauth_instance`, `plaid_link`, `api_key`, `app_password`, `github_app`, `device`; `device` is the final member.
- **catalog-prefix**: The members before `device` MUST equal, element for element and in order, the `authMethods` array of `catalog/providers.json`.
- **device-not-in-catalog**: `device` MUST NOT appear in the `authMethods` array of `catalog/providers.json`; it is this repo's own addition.
- **enumerable**: The component MUST expose the full ordered list of members at runtime (`AuthMethod.allCases` in Swift, `AUTH_METHODS` in TypeScript).
- **ts-list-readonly**: The TypeScript `AUTH_METHODS` list MUST be a readonly tuple of string literals, so that `AuthMethod` is the union of exactly those literals.
- **swift-raw-value**: The Swift enum MUST use the member's string identifier as its raw value; the Swift case names are `oauth`, `oauthInstance`, `plaidLink`, `apiKey`, `appPassword`, `githubApp` and `device`, so `oauthInstance`, `plaidLink`, `apiKey`, `appPassword` and `githubApp` differ from their identifiers.
- **swift-codable-form**: A Swift `AuthMethod` MUST encode to, and decode from, its single raw string identifier.
- **swift-unknown-decode**: Decoding a string that is not one of the seven identifiers MUST fail with a decoding error rather than produce a member; this is the behavior the standard `Codable` conformance gives a `String`-backed enum, and the source adds no fallback case.
- **value-semantics**: A member MUST be an immutable value that compares equal to itself and to no other member, and that can be used as a set element or dictionary key (`Hashable` in Swift, a string literal in TypeScript).
- **swift-sendable**: The Swift type MUST conform to `Sendable`, so a member can cross concurrency domains.
- **ts-no-runtime-guard**: The TypeScript module exports no runtime validator for `AuthMethod`, so a consumer MUST NOT rely on the `AuthMethod` type to validate a string read at runtime; a string cast to `AuthMethod` is accepted unchecked. Whether the module should add a parser is a pending Design Decision.
- **no-credential-data**: A member MUST carry no data beyond its identity: no credential, token, scope or provider id.

