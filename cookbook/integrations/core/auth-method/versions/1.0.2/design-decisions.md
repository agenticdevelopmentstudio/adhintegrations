
**Decision**: `device` is appended after the six catalog members instead of being added to adhbackend's union.
**Rationale**: Both sources' comments say `device` is for integrations that need no hub credential, which adhbackend has no reason to model. Keeping it last leaves the catalog's six as an unbroken prefix, which the tests compare directly.
**Approved**: pending

**Decision**: The order of the six catalog members is copied from adhbackend's union and checked against `catalog/providers.json` by a test on each platform.
**Rationale**: Two platforms duplicate a union that another repo owns. Copying the order and testing it against the generated catalog turns drift into a failing test.
**Approved**: pending

**Decision**: The Swift case names are camelCase while the raw values are snake_case identifiers (`oauthInstance` is `oauth_instance`).
**Rationale**: Swift naming convention applies to case names; the wire value stays identical to the TypeScript literals and the adhbackend union, so one string means the same method on every platform.
**Approved**: pending

**Decision**: Whether the TypeScript module adds a runtime parser (such as `parseAuthMethod(value: unknown): AuthMethod | undefined`, or a type guard) so untrusted JSON fails at the boundary as Swift decoding does, or leaves the gap in place.
**Rationale**: Today the module exports only `AUTH_METHODS` and the `AuthMethod` type, so an unchecked cast is accepted (ts-no-runtime-guard). A parser would make TypeScript match swift-unknown-decode but needs a new requirement and vectors; leaving it keeps the module to naming only, and a port that must tolerate a newer backend adds that behavior itself.
**Approved**: pending

**Decision**: A Kotlin port fails to decode an unknown string, with no fallback entry, as Swift decoding and the WinUI `JsonStringEnumConverter` already do.
**Rationale**: No Kotlin code exists yet. Failing keeps every platform alike on input from a newer backend; a fallback entry would tolerate it instead. The choice binds the port before it is written, so it is the owner's.
**Approved**: pending
