
This module is the data side of the integrations package: the descriptors the package ships. It defines two `IntegrationDescriptor` values, `gmailMail` and `hubMail`, and one list that holds them, in the same order on both platforms. Both values name the catalog provider `gmail`. They differ in where sync runs and in which parts ship. `gmailMail` is Gmail on the device: on-device Google OAuth, device sync, the mail browser, Gmail settings and the mail MCP tools. `hubMail` is Gmail through the hub: the hub's Gmail OAuth connection, synced by the backend, with no UI and no model access of its own.

The shared contract is the field values of the two descriptors and the order of the list. The platforms diverge in spelling and in what "absent" means:

| Concern | Swift | TypeScript |
|---------|-------|------------|
| Descriptor values | `IntegrationDescriptor.gmailMail`, `IntegrationDescriptor.hubMail` (static constants in extensions) | `gmailMail`, `hubMail` (module constants) |
| List | `IntegrationDescriptor.all`, typed as an array | `INTEGRATION_DESCRIPTORS`, typed `readonly IntegrationDescriptor[]` |
| Sync | `sync: .device` or `.backend` (`SyncPart` enum case) | `sync: { location: 'device' }` or `{ location: 'backend' }` |
| Auth | `ConnectionPart(authMethods: [.oauth])` | `{ authMethods: ['oauth'] }` |
| Model access on `hubMail` | `modelAccess: nil` | key absent |

The module contains no functions and performs no work beyond building the constants. The `IntegrationDescriptor` type, the part types and `AuthMethod` live in sibling files and are specified in [adhintegrations.ingredient.integrations.core.integration-descriptor](cookbook:ff90e37c-5ee1-491a-ba3f-60523ecc3dde) and [adhintegrations.ingredient.integrations.core.auth-method](cookbook:a9948e27-83f0-4d14-a988-efb6c956f83c). The provider check (`ProviderCatalog.missingProviders` in Swift, `missingProviders` in TypeScript) is not part of this ingredient.

