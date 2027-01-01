
- **Empty or missing identifier**: The empty string and an absent value are not members. Swift `AuthMethod(rawValue: "")` returns `nil`; TypeScript rejects the literal `''` at compile time but has no runtime check for a string read at runtime.
- **Unlisted identifier on decode**: A Swift decode of any string outside the seven fails with a decoding error; there is no catch-all member.
- **Case and spelling variants**: Identifiers are matched exactly. `OAuth`, `oauth-instance` and `plaidLink` are not members in Swift. TypeScript does not check them at runtime.
- **Unchecked cast in TypeScript**: `value as AuthMethod` yields an unchecked string. A consumer that parses untrusted JSON gets no runtime guard from this module (ts-no-runtime-guard).
- **Boundary of the list**: The list has a fixed length of seven, with `oauth` first and `device` last. Adding a member between `github_app` and `device`, or after `device`, breaks the catalog-prefix and member-order requirements and is caught by vectors 001 and 002.
- **Catalog drift**: If adhbackend's union gains, loses or reorders a member, `catalog/providers.json` changes on the next `tools/sync_catalog.py` run, and vectors 001 and 002 fail until this list is brought back in step.
- **Concurrent access**: Not applicable. Every member is an immutable constant; Swift marks the type `Sendable`, and the TypeScript tuple is a module-level `as const` value read by single-threaded code.
- **Error states, network and offline**: Not applicable. The component performs no I/O; its only failure path is the Swift decode error under swift-unknown-decode.

