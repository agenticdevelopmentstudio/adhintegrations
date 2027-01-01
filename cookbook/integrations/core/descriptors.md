---
id: 913155f7-486b-4be6-bbc8-38fede2ed3ce
title: "Built-in Integration Descriptors"
type: ingredient
version: 1.1.3
status: review
language: en
created: 2026-12-03
modified: 2027-01-01
author: Mike Fullerton
copyright: 2026 Mike Fullerton
license: MIT
summary: "The two shipped IntegrationDescriptor values (gmailMail, hubMail) and the list that exports them in a fixed order, in Swift and TypeScript."
platforms:
  - swift
  - macos
  - ios
  - typescript
  - web
tags:
  - integrations
  - descriptor
  - gmail
depends-on:
  - ff90e37c-5ee1-491a-ba3f-60523ecc3dde
  - a9948e27-83f0-4d14-a988-efb6c956f83c
related: []
references: []
approved-by: ""
approved-date: ""
---

# Built-in Integration Descriptors

## Overview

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

## Behavioral Requirements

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

## Appearance

Not applicable — this is a set of data constants, not a visual component.

## States

Not applicable — this is a set of data constants, not a visual component. The module has no runtime state machine: its exports are assigned once and never change through this module's code.

## Accessibility

Not applicable — this is a set of data constants, not a visual component.

## Conformance Test Vectors

Vectors 1 to 4 are the assertions of the Swift suite `IntegrationDescriptorTests` and of `ProviderCatalogTests` in `packages/apple/ADHIntegrations/Tests/ADHIntegrationsCoreTests/`. Vectors 5 to 8 are the assertions of the `built-in descriptors` suite in `packages/web/packages/core/src/__tests__/descriptors.test.ts`. Vector 9 is derived from the sources and is not yet tested. Vector 10 is the Swift test `descriptorToolsAreTheToolSourceTools` in `packages/apple/ADHIntegrations/Tests/ADHIntegrationsGmailTests/GmailMailDescriptorTests.swift`, an integration check with the mail tool source, which is outside this ingredient. Vector 4 is an integration check with the provider catalog, which is outside this ingredient, so it maps to no requirement of this ingredient.

| ID | Requirements | Input | Expected |
|----|-------------|-------|----------|
| descriptors-001 | export-gmail-mail, gmail-mail-provider, gmail-mail-auth-methods, gmail-mail-sync-location, gmail-mail-operational-ui, gmail-mail-configuration-ui, gmail-mail-mcp-tools | Swift: read `IntegrationDescriptor.gmailMail` (test `gmailMailHasTheDecidedValues`); the tool order is pinned against the literal list here, and against `MailToolSource` by descriptors-010 | provider `gmail`; connection equals `ConnectionPart(authMethods: [.oauth])`; sync is `.device`; both UI flags `true`; modelAccess equals `ModelAccessPart` with the seven tool names in the listed order |
| descriptors-002 | export-hub-mail, hub-mail-provider, hub-mail-auth-methods, hub-mail-sync-location, hub-mail-operational-ui, hub-mail-configuration-ui, hub-mail-no-model-access-swift | Swift: read `IntegrationDescriptor.hubMail` (test `hubMailHasTheDecidedValues`) | provider `gmail`; connection equals `ConnectionPart(authMethods: [.oauth])`; sync is `.backend`; both UI flags `false`; modelAccess is `nil` |
| descriptors-003 | export-descriptor-list, descriptor-list-contents, descriptor-list-no-duplicates | Swift: read `IntegrationDescriptor.all` (test `allHoldsBothDescriptorsWithoutDuplicates`) | Equals `[.gmailMail, .hubMail]`, and `Set(all).count == all.count` (the two values differ in `sync`, `operationalUI`, `configurationUI` and `modelAccess`) |
| descriptors-004 | none (integration check) | Integration check (not a check of this ingredient's own rules). Swift: `ProviderCatalog.missingProviders(in: IntegrationDescriptor.all)` (test `everyDescriptorProviderIsInTheCatalog`) | Returns `[]`: both listed descriptors name a provider the catalog lists |
| descriptors-005 | export-gmail-mail, gmail-mail-provider, gmail-mail-auth-methods, gmail-mail-sync-location, gmail-mail-operational-ui, gmail-mail-configuration-ui, gmail-mail-mcp-tools | TypeScript: read `gmailMail` (test `gmailMail is the decided Gmail mail descriptor`) | Strictly equals the object with provider `gmail`, connection `{ authMethods: ['oauth'] }`, sync `{ location: 'device' }`, both UI flags `true` and modelAccess holding the seven tool names in the listed order |
| descriptors-006 | export-hub-mail, hub-mail-provider, hub-mail-auth-methods, hub-mail-sync-location, hub-mail-operational-ui, hub-mail-configuration-ui | TypeScript: read `hubMail` (test `hubMail is the decided hub mail descriptor, with no modelAccess`) | Strictly equals `{ provider: 'gmail', connection: { authMethods: ['oauth'] }, sync: { location: 'backend' }, operationalUI: false, configurationUI: false }` |
| descriptors-007 | hub-mail-no-model-access-typescript | TypeScript: evaluate `'modelAccess' in hubMail` (same test) | `false` |
| descriptors-008 | export-descriptor-list, descriptor-list-contents, descriptor-list-identity-typescript | TypeScript: read `INTEGRATION_DESCRIPTORS` (test `INTEGRATION_DESCRIPTORS is [gmailMail, hubMail]`) | Length is 2; `[0]` is `gmailMail` and `[1]` is `hubMail` under `toBe` |
| descriptors-009 (not yet tested) | no-load-side-effects | TypeScript: import the module with no network or filesystem available. Swift: read `IntegrationDescriptor.all` with no network | Both succeed and every descriptor is defined |
| descriptors-010 | none (integration check) | Integration check. Swift: compare `IntegrationDescriptor.gmailMail.modelAccess?.mcpTools` with the names of `MailToolSource(client:).toolDefinitions()` in `ADHIntegrationsGmail` (test `descriptorToolsAreTheToolSourceTools`) | Equal, in the same order |

SHOULD requirement `list-is-readonly-by-type` has no vector: in TypeScript the property is compile-time only and the source has no runtime check to assert against, and in Swift the `let` is enforced by the compiler; the rationale is in Design Decisions.
## Edge Cases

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

## Configuration

The module takes no parameters, environment variables or injected dependencies.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| None | n/a | n/a | The module is fixed data; the only configuration is editing the source literals. |

## Deep Linking

Not applicable: the module is a set of data constants and registers no URLs or routes.

## Localization

Not applicable: the module contains no user-facing strings. Its strings (`gmail`, tool names) and enum cases (`oauth`, `device`, `backend`) are identifiers, not display text.

## Accessibility Options

Not applicable: the module is a set of data constants with no visual or motion behavior.

## Feature Flags

Not applicable: the module reads no flags; both descriptors are always present in the list.

## Analytics

Not applicable: the module emits no events.

## Privacy

Not applicable: the module holds no user data or credentials. It names an auth method (`oauth`) and tool names but stores no token, and it never leaves the process by its own action.

## Logging

Not applicable: the module makes no log calls.

## Platform Notes

- **SwiftUI**: Source files are `IntegrationDescriptor+All.swift`, `IntegrationDescriptor+GmailMail.swift` and `IntegrationDescriptor+HubMail.swift` in `packages/apple/ADHIntegrations/Core/`, each an `extension IntegrationDescriptor` with a `public static let`. Both values call the public initializer with all six arguments written out (`provider`, `connection`, `sync`, `operationalUI`, `configurationUI`, `modelAccess`) and rely on no defaults: `gmailMail` passes `ModelAccessPart(mcpTools: [...])`, and `hubMail` passes `false`, `false` and `modelAccess: nil` explicitly. A port should write all six out too, not lean on its own defaults. Views read them as plain data; a `ForEach` over `IntegrationDescriptor.all` needs an explicit id because the type is not `Identifiable`. Tests use Swift Testing (`@Suite`, `@Test`, `#expect`).
- **Compose**: Port the type as [integration-descriptor](cookbook:ff90e37c-5ee1-491a-ba3f-60523ecc3dde) describes, then hold the two constants as top-level `val`s and the list as `val ALL: List<IntegrationDescriptor>`. A data class gives the structural equality that Swift `Hashable` gives, so the no-duplicates check is `list.toSet().size == list.size`. A Kotlin `List` is read-only by interface, like the Swift `let` array.
- **React/Web**: Source platform for TypeScript. `packages/web/packages/core/src/descriptors.ts` holds the constants and imports only the type from `./integration-descriptor`. Tests are in `packages/web/packages/core/src/__tests__/descriptors.test.ts` (Vitest) and import through the package barrel `../index`. The `readonly` modifier on the list is type-level only and the objects are not frozen. An absent key replaces Swift's `nil`, and TypeScript leaves `operationalUI` and `configurationUI` optional on the type while these two descriptors always set them.
- **AppKit / UIKit**: Same Swift source as SwiftUI; the type is UI-framework independent and `Sendable`, so it can cross actor boundaries into AppKit or UIKit controllers unchanged, and the files are shared by the macOS and iOS targets of `ADHIntegrationsCore` with no AppKit or UIKit dependency.
- **WinUI 3**: Port the type as [integration-descriptor](cookbook:ff90e37c-5ee1-491a-ba3f-60523ecc3dde) describes, then hold the two descriptors as `public static readonly` fields on a static class (the CLR initializes them lazily and thread-safely, as Swift does for static `let`) and expose `IReadOnlyList<IntegrationDescriptor>` for the list, built with `Array.AsReadOnly` or an `ImmutableArray`. Records compare `List<T>` and arrays by reference, so make the nested part types compare by value before porting the equality and no-duplicates vectors. WinUI 3 has no counterpart to the operational and configuration UI flags beyond booleans a view model may read.

## Reference Implementations

| Platform | Location | Conformance |
|----------|----------|-------------|
| web | `packages/web/packages/core/src/descriptors.ts` | confirmed (1.1.1) |
| apple | `packages/apple/ADHIntegrations/Core/IntegrationDescriptor+All.swift` | confirmed (1.1.1) |
| apple | `packages/apple/ADHIntegrations/Core/IntegrationDescriptor+GmailMail.swift` | confirmed (1.1.1) |
| apple | `packages/apple/ADHIntegrations/Core/IntegrationDescriptor+HubMail.swift` | confirmed (1.1.1) |

## Design Decisions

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

## Compliance

| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | Best Practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | Best Practices |

Separation of concerns passes: each module holds only data, the Swift side puts each descriptor and the list in its own file, and validation, the auth method type and the type definition stay in sibling files. Unit test coverage is partial: every field of both descriptors, the absent model access on `hubMail`, and the list's contents, order and uniqueness are asserted by the Swift and TypeScript suites, and the Swift catalog test checks that every descriptor provider is listed. The gaps: no test asserts `no-load-side-effects` (descriptors-009). The TypeScript `readonly` runtime-immutability gap has no test because the source has no runtime behavior to assert.

## Change History

| Version | Date | Author | Summary |
|---------|------|--------|---------|
| 1.1.3 | 2027-01-01 | Mike Fullerton | Compliance cites guideline rules in place of the retired compliance checks |
| 1.1.2 | 2026-12-03 | Mike Fullerton | Backing tests written for the vectors that had none (Phase 2); compliance updated |
| 1.1.1 | 2026-12-03 | Mike Fullerton | Initial creation, with cookr lint's convention and quality fixes; product questions recorded as pending decisions |
| 1.1.0 | 2026-12-03 | Mike Fullerton | Cover the Swift side: gmailMail, hubMail and all in ADHIntegrationsCore alongside the TypeScript constants |
