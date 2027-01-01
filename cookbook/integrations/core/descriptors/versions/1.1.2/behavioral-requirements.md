
- **export-gmail-mail**: The module MUST expose a descriptor named `gmailMail` of type `IntegrationDescriptor`, as `IntegrationDescriptor.gmailMail` in Swift and as an exported constant in TypeScript.
- **gmail-mail-provider**: `gmailMail.provider` MUST be the string `gmail`.
- **gmail-mail-auth-methods**: `gmailMail.connection` MUST hold exactly one auth method, `oauth`.
- **gmail-mail-sync-location**: `gmailMail` MUST sync on the device: `sync` is `.device` in Swift and `{ location: 'device' }` in TypeScript.
- **gmail-mail-operational-ui**: `gmailMail.operationalUI` MUST be `true`.
- **gmail-mail-configuration-ui**: `gmailMail.configurationUI` MUST be `true`.
- **gmail-mail-mcp-tools**: `gmailMail.modelAccess.mcpTools` MUST be exactly the seven names `mail_list_accounts`, `mail_list_labels`, `mail_list_messages`, `mail_get_message`, `mail_get_thread`, `mail_modify_labels`, `mail_move_messages`, in that order. The literal list above is the contract.
- **export-hub-mail**: The module MUST expose a descriptor named `hubMail` of type `IntegrationDescriptor`, as `IntegrationDescriptor.hubMail` in Swift and as an exported constant in TypeScript.
- **hub-mail-provider**: `hubMail.provider` MUST be the string `gmail`.
- **hub-mail-auth-methods**: `hubMail.connection` MUST hold exactly one auth method, `oauth`.
- **hub-mail-sync-location**: `hubMail` MUST sync on the backend: `sync` is `.backend` in Swift and `{ location: 'backend' }` in TypeScript.
- **hub-mail-operational-ui**: `hubMail.operationalUI` MUST be `false`.
- **hub-mail-configuration-ui**: `hubMail.configurationUI` MUST be `false`.
- **hub-mail-no-model-access-swift**: In Swift, `hubMail.modelAccess` MUST be `nil`.
- **hub-mail-no-model-access-typescript**: In TypeScript, `hubMail` MUST NOT have a `modelAccess` property; the key is absent, not set to `undefined`.
- **export-descriptor-list**: The module MUST expose the list of shipped descriptors: `IntegrationDescriptor.all` in Swift and `INTEGRATION_DESCRIPTORS` (typed `readonly IntegrationDescriptor[]`) in TypeScript.
- **descriptor-list-contents**: The list MUST contain exactly two entries, `gmailMail` at index 0 and `hubMail` at index 1.
- **descriptor-list-no-duplicates**: The list MUST NOT contain two equal descriptors.
- **descriptor-list-identity-typescript**: In TypeScript, the list entries MUST be the same object references as the exported `gmailMail` and `hubMail`, not copies. Swift has no reference identity for a struct, so the Swift contract is value equality.
- **no-load-side-effects**: Building the constants MUST NOT perform I/O, network calls or mutation of any other module's state.
- **list-is-readonly-by-type**: Callers SHOULD treat the list as read-only. In TypeScript the `readonly` type forbids mutation at compile time only and the constants are not frozen at runtime; in Swift the list is a `let`, which makes the array immutable (see Design Decisions for why this is a SHOULD).

Concurrency: the constants are immutable values with no operations to order; the Swift `Sendable` and `Hashable` conformances are specified in [adhintegrations.ingredient.integrations.core.integration-descriptor](cookbook:ff90e37c-5ee1-491a-ba3f-60523ecc3dde). Static `let` properties are initialized once, lazily and thread-safely, by the Swift runtime. In TypeScript the module is plain data built once at import time in single-threaded JavaScript. Persistence, caching and network effects: none.

