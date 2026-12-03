
**Decision**: Two descriptors share provider `gmail` and differ by sync location (`device` versus `backend`).
**Rationale**: Reconstructed from the code's doc comments, which describe two ways to reach Gmail mail: on the device with the user's own OAuth, or through the hub's connection synced by the backend. Modelling each as a separate integration avoids a mode flag on one provider; the owner has not stated the product reason.
**Approved**: pending

**Decision**: `hubMail` has no model access: `nil` in Swift, an absent key in TypeScript.
**Rationale**: Reconstructed from the code: the Swift doc comment says "no UI and no model access of its own", and hub mail ships no MCP tools from this package. An absent key and an `undefined` value are distinct under `toStrictEqual`, so the TypeScript form is part of the contract. The owner has not stated the product reason.
**Approved**: pending

**Decision**: The literal `mcpTools` list in gmail-mail-mcp-tools is the contract; adhsdk's `MailToolSource` order is not enforced.
**Rationale**: The doc comments on `gmailMail` in both sources say the order follows adhsdk's `MailToolSource`, and `MailToolSource` (now `packages/apple/ADHIntegrations/Gmail/MCP/MailToolSource.swift` in this repo) registers the same seven names in the same order. The requirement states only the literal values, which the tests pin; `GmailMailDescriptorTests` (descriptors-010) also fails when the two drift apart.
**Approved**: pending

**Decision**: The TypeScript list is typed `readonly` but the array and objects are not frozen at runtime, so read-only use is a SHOULD.
**Rationale**: Reconstructed from the code: a SHOULD is all the source supports, because it offers no runtime guarantee a port could verify, and a port may choose a stronger immutable collection. Whether to freeze the TypeScript constants (`Object.freeze` or `as const`) and make read-only a MUST on both platforms is an open product choice; until the owner decides, the SHOULD stands.
**Approved**: pending

**Decision**: Descriptors are static source literals, not read from `catalog/providers.json`.
**Rationale**: The module imports no catalog data; provider validity is checked separately against ids a caller supplies (`ProviderCatalog.missingProviders` in Swift, `missingProviders` in TypeScript). Keeping the data and the check apart lets the descriptors build with no I/O.
**Approved**: pending

**Decision**: Identity of list entries is a TypeScript-only requirement; Swift states value equality instead.
**Rationale**: A Swift struct has no reference identity, so the Swift test compares `all` to `[.gmailMail, .hubMail]` by `Hashable` equality, while the TypeScript test uses `toBe`, which checks the same object.
**Approved**: pending

**Decision**: The two descriptors have no identifier of their own and the module names no key consumers must use.
**Rationale**: `IntegrationDescriptor` has no `id` field today, and `gmailMail` and `hubMail` share provider `gmail`, so a consumer keyed by `provider` alone collides (see Edge Cases). Adding a stable `id` field to `IntegrationDescriptor` and naming it as the consumer key is an open product choice owned by the integration-descriptor ingredient; until the owner decides, no key is required of consumers.
**Approved**: pending

