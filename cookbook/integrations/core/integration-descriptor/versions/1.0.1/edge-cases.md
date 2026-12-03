
- **Empty provider string**: Both implementations accept `""` as `provider`; nothing validates it at construction (`provider-not-validated-at-construction`). On web, `missingProviders` reports `""` as missing unless the supplied ids contain `""`.
- **Misspelled provider**: A descriptor whose provider is not a catalog id (for example `gmial`) is constructed without error; web `missingProviders` reports it by name (`missing-providers-result`, vector 009).
- **Empty descriptors list**: `missingProviders([], ids)` returns `[]` (`missing-providers-empty-descriptors`, vector 011).
- **Empty provider ids list**: With `providerIds` empty, every distinct descriptor provider is reported, once each, in first-seen order (`missing-providers-empty-ids`, vector 014).
- **Duplicate providers across descriptors**: Two descriptors sharing a provider (the built-in `gmailMail` and `hubMail` both use `gmail`) are legal; a missing duplicate provider is reported once (`missing-providers-order`, vector 010).
- **Empty authMethods or mcpTools**: Neither platform rejects an empty `authMethods` list or an empty `mcpTools` list; each is stored as given.
- **Sync part serialization**: The sync location values are `backend` and `device` on both platforms. Neither source defines a wire form for a whole descriptor (see Platform Notes for the Apple `Codable` details).
- **Web `modelAccess: {}`**: A present `modelAccess` with no `mcpTools` is accepted and stored as given; it declares no tool names (`mcp-tools-absent-means-undeclared`).
- **Absent web UI flag**: An absent `operationalUI` or `configurationUI` is undefined, not false; how consumers read it is a pending Design Decision.
- **Concurrent access**: On Apple the type is `Sendable` with immutable stored properties, so concurrent reads are safe and there is no mutation to order. On web the code is single-threaded and `missingProviders` mutates only its own local list.
- **Error states and offline state**: Not applicable — the type and `missingProviders` perform no I/O, so they have no dependency that can fail or disconnect; the catalog file is read by the caller (the web test reads `catalog/providers.json`).
- **Boundary values**: Not applicable — the only constrained inputs are the two-case sync location and the `AuthMethod` list, both typed by this ingredient and the AuthMethod ingredient; no numeric bounds exist.
- **Apple-side catalog check**: The Apple type has no `missingProviders`; a misspelled Apple provider is caught only by a test in the module, never by an API on the type.

