
- **Empty or missing input**: The module takes no input, so there is no null or empty case. Level: not applicable.
- **Absent optional fields**: `hubMail` has no model access. In Swift `hubMail.modelAccess` is `nil`; in TypeScript reading `hubMail.modelAccess` gives `undefined` and `'modelAccess' in hubMail` is `false`. Level: MUST (hub-mail-no-model-access-swift, hub-mail-no-model-access-typescript).
- **Duplicate provider**: Both descriptors name provider `gmail`. A consumer that keys descriptors by `provider` alone collides on the second entry. The module does not prevent this, names no key consumers must use, and states no requirement about it. Level: not a requirement; see Design Decisions.
- **Boundary values**: The list has exactly two entries; there is no minimum, maximum or paging. Adding a descriptor means editing the array literal in source. Level: MUST for the current contents (descriptor-list-contents).
- **Order**: List order is `gmailMail` then `hubMail`, and `mcpTools` order is the literal list in gmail-mail-mcp-tools, which `MailToolSource` matches, checked by descriptors-010. Consumers SHOULD NOT assume any other order.
- **Error states**: The module has no operations, so it raises and returns no errors. A mistyped literal is caught by the Swift or TypeScript compiler against `IntegrationDescriptor`, not at runtime. Level: not applicable at runtime.
- **Concurrent access**: Not applicable: Swift values are `Sendable` immutable constants and TypeScript modules run single-threaded, so reads cannot interleave with writes.
- **Offline or disconnected state**: Not applicable: the module performs no network access. The sync location names where sync runs for the integration; this module neither syncs nor checks connectivity.
- **Runtime mutation (TypeScript)**: Code that casts away `readonly` can push to `INTEGRATION_DESCRIPTORS` or modify a descriptor, and the module does not stop it. Level: callers SHOULD NOT do this, per list-is-readonly-by-type; nothing in the source enforces it. Swift cannot mutate its `let` constants.
- **Unknown provider**: This module does not check that `gmail` exists in the provider catalog. That check is `ProviderCatalog.missingProviders` in Swift and `missingProviders` in `integration-descriptor.ts` in TypeScript, which a caller runs against the catalog's ids.

