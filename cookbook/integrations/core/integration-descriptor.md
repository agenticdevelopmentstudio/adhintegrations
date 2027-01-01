---
id: ff90e37c-5ee1-491a-ba3f-60523ecc3dde
title: "IntegrationDescriptor"
type: ingredient
version: 1.0.3
status: review
language: en
created: 2026-12-03
modified: 2027-01-01
author: Mike Fullerton
copyright: 2026 Mike Fullerton
license: MIT
summary: "Value type naming one integration: its catalog provider and which of five parts it has; the web side adds a pure check for unknown provider ids."
platforms:
  - swift
  - macos
  - ios
  - typescript
  - web
tags:
  - integrations
  - descriptor
  - catalog
depends-on:
  - a9948e27-83f0-4d14-a988-efb6c956f83c
related:
  - 913155f7-486b-4be6-bbc8-38fede2ed3ce
references: []
approved-by: ""
approved-date: ""
---

# IntegrationDescriptor

## Overview

`IntegrationDescriptor` describes one integration: the catalog provider it talks to and which of the five parts it has (connection, sync, operational UI, configuration UI, model access). It is plain data with no behavior beyond construction and equality on Apple. The web implementation adds one pure function, `missingProviders`, that reports descriptor providers absent from a caller-supplied list of catalog ids.

The TypeScript doc comment declares that the interface "Mirrors the Swift `IntegrationDescriptor` in `ADHIntegrationsCore`". The shared contract is the six fields below. The platforms diverge in how the part fields are typed and in the web-only function; both are called out as requirements.

The part types `ConnectionPart`, `SyncPart` and `ModelAccessPart` (and the web inline shapes that correspond to them) are specified here, in this ingredient; they have no ingredients of their own. `AuthMethod` has its own ingredient: [adhintegrations.ingredient.integrations.core.auth-method](cookbook:a9948e27-83f0-4d14-a988-efb6c956f83c). The built-in descriptors (`gmailMail`, `hubMail`) and the `all` list are specified in the [adhintegrations.ingredient.integrations.core.descriptors](cookbook:913155f7-486b-4be6-bbc8-38fede2ed3ce) ingredient.

## Behavioral Requirements

- **provider-field**: An IntegrationDescriptor MUST carry a `provider` string, the catalog provider id (adhbackend's `PROVIDER_CATALOG`, for example `gmail`).
- **provider-required**: An IntegrationDescriptor MUST NOT be constructible without a `provider`; it is the only required field on both platforms.
- **provider-not-validated-at-construction**: Constructing an IntegrationDescriptor MUST NOT check `provider` against the catalog; the check is a separate call (`missingProviders` on web) or a test.
- **connection-part**: An IntegrationDescriptor MAY carry a `connection` part holding the list of auth methods a connection uses (`authMethods`); absence means the integration has no connection part.
- **sync-part**: An IntegrationDescriptor MAY carry a `sync` part saying where sync runs, either `backend` or `device`; absence means the integration has no sync part.
- **operational-ui-flag**: An IntegrationDescriptor MAY carry the `operationalUI` flag; true means the integration ships a UI for using its data (the doc comment's example is the mail browser). Default handling is set by `apple-defaults` and `web-optional-fields`.
- **configuration-ui-flag**: An IntegrationDescriptor MAY carry the `configurationUI` flag; true means the integration ships a UI for connecting and configuring. Default handling is set by `apple-defaults` and `web-optional-fields`.
- **model-access-part**: An IntegrationDescriptor MAY carry a `modelAccess` part holding MCP tool names (`mcpTools`); absence means models have no declared access path.
- **apple-defaults**: The Apple initializer MUST default `connection`, `sync` and `modelAccess` to nil and `operationalUI` and `configurationUI` to false, so that `IntegrationDescriptor(provider: "x")` has every part off.
- **web-optional-fields**: The web interface MUST treat `connection`, `sync`, `operationalUI`, `configurationUI` and `modelAccess` as optional properties; an absent boolean is undefined, not false.
- **apple-part-types**: The Apple type MUST express the parts as `ConnectionPart?`, `SyncPart?` and `ModelAccessPart?`, each a `public let` property of `IntegrationDescriptor`.
- **apple-connection-part**: The Apple `ConnectionPart` MUST be a public struct with one `public let authMethods: [AuthMethod]`, built by `init(authMethods:)`, and conforming to `Sendable` and `Hashable`.
- **apple-sync-part**: The Apple `SyncPart` MUST be a public enum with `String` raw values and exactly two cases, `backend` and `device`, conforming to `Sendable` and `Hashable`; it is the sync value itself, with no wrapping struct, so Apple reads `descriptor.sync == .device` where web reads `sync.location`.
- **apple-model-access-part**: The Apple `ModelAccessPart` MUST be a public struct with one `public let mcpTools: [String]` (documented as MCP tool names in the order the tool source registers them), built by `init(mcpTools:)`, and conforming to `Sendable` and `Hashable`.
- **web-part-shapes**: The web interface MUST express the parts as inline object shapes: `{ authMethods: AuthMethod[] }`, `{ location: 'backend' | 'device' }` and `{ mcpTools?: string[] }`; `authMethods` and `location` are required inside their present part, and `AuthMethod` is imported from `./auth-method`.
- **mcp-tools-optionality**: The `mcpTools` list MUST be required inside the Apple `ModelAccessPart` and MAY be omitted inside the web `modelAccess` object.
- **apple-value-semantics**: The Apple type MUST be a `Sendable` and `Hashable` value type, so descriptors compare by all six fields and can be placed in a `Set`; the part types are `Hashable` too, which the synthesized conformance needs.
- **web-structural-equality**: The web interface MUST be a plain data shape with no identity semantics: an `interface` with exactly the six declared properties above.
- **missing-providers-result**: On web, `missingProviders(descriptors, providerIds)` MUST return the `provider` values of `descriptors` that are not in `providerIds`.
- **missing-providers-order**: On web, `missingProviders` MUST list each missing provider once, in the order first seen.
- **missing-providers-pure**: On web, `missingProviders` MUST NOT read the catalog itself or mutate its arguments; the caller supplies the catalog ids.
- **missing-providers-signature**: On web, `missingProviders` MUST have the signature `missingProviders(descriptors: readonly IntegrationDescriptor[], providerIds: readonly string[]): string[]`, where `providerIds` is the catalog's provider ids.
- **missing-providers-empty-descriptors**: On web, `missingProviders` MUST return `[]` when `descriptors` is empty.
- **missing-providers-empty-ids**: On web, `missingProviders` MUST report every distinct descriptor provider, once each in first-seen order, when `providerIds` is empty.
- **mcp-tools-absent-means-undeclared**: On web, this module MUST NOT treat `modelAccess: {}` (the part present, `mcpTools` omitted) differently from `{ mcpTools: [] }`; both declare a model-access part with no tool names, and the only difference from an absent `modelAccess` is that the property exists.
- **no-network-no-io**: IntegrationDescriptor construction MUST NOT perform file, network or process side effects on either platform.

## Appearance

Not applicable — this is a data type with one pure helper, not a visual component.

## States

Not applicable — this is a data type with one pure helper, not a visual component. The type holds no runtime state machine; a descriptor is immutable on Apple (`let` properties) and a plain object on web.

## Accessibility

Not applicable — this is a data type with one pure helper, not a visual component.

## Conformance Test Vectors

| ID | Requirements | Input | Expected |
|----|-------------|-------|----------|
| integration-descriptor-001 | apple-defaults, provider-required | Apple: `IntegrationDescriptor(provider: "x")` (test `initDefaultsLeaveEveryPartOff`) | `connection`, `sync`, `modelAccess` are nil; `operationalUI` and `configurationUI` are false |
| integration-descriptor-002 | provider-field, connection-part, sync-part, operational-ui-flag, configuration-ui-flag, model-access-part, apple-part-types | Apple fixture: `IntegrationDescriptor(provider: "p", connection: ConnectionPart(authMethods: [.oauth]), sync: .device, operationalUI: true, configurationUI: true, modelAccess: ModelAccessPart(mcpTools: ["a", "b"]))` (test `everyPartIsKeptAsGiven` in `IntegrationDescriptorFixtureTests`) | `provider` is `p`; `connection` equals `ConnectionPart(authMethods: [.oauth])`; `sync` equals `.device`; both UI flags true; `modelAccess.mcpTools` is `["a", "b"]` |
| integration-descriptor-003 | sync-part, model-access-part, operational-ui-flag, configuration-ui-flag | Apple fixture: `IntegrationDescriptor(provider: "p", sync: .backend)` (test `backendSyncAloneLeavesTheRestOff` in `IntegrationDescriptorFixtureTests`) | `sync` equals `.backend`; both UI flags false; `modelAccess` is nil |
| integration-descriptor-005 | web-part-shapes, web-structural-equality | Web fixture: `{ provider: 'p', connection: { authMethods: ['oauth'] }, sync: { location: 'device' }, operationalUI: true, configurationUI: true, modelAccess: { mcpTools: ['a', 'b'] } }` typed as `IntegrationDescriptor` (test `carries every part as given (integration-descriptor-005)` in `integration-descriptor.test.ts`) | The object type-checks; `connection.authMethods` is `['oauth']`, `sync.location` is `'device'`, both flags true, `modelAccess.mcpTools` is `['a', 'b']` |
| integration-descriptor-006 | web-optional-fields, mcp-tools-optionality | Web fixture: `{ provider: 'p', sync: { location: 'backend' } }` (test `leaves unnamed parts absent (integration-descriptor-006)` in `integration-descriptor.test.ts`) | Type-checks; `sync.location` is `'backend'`; `'modelAccess' in` the object is false; `operationalUI` is undefined |
| integration-descriptor-008 | missing-providers-result | Web fixture: `missingProviders([{ provider: 'gmail' }], ['gmail', 'x'])` (test `returns nothing when every provider is known (integration-descriptor-008)` in `integration-descriptor.test.ts`; the built-in check, `names every built-in descriptor provider`, belongs to descriptors) | Returns `[]` |
| integration-descriptor-009 | missing-providers-result, provider-not-validated-at-construction | Web: `[{ provider: 'gmial' }]` against the catalog ids (test `reports a misspelled provider by name`) | Returns `['gmial']`; the fixture `{ provider: 'gmial' }` type-checks as an `IntegrationDescriptor` |
| integration-descriptor-010 | missing-providers-order | Web: providers `b`, `gmail`, `a`, `b` against ids containing `gmail` (test `reports each missing provider once, in order first seen`) | Returns `['b', 'a']` |
| integration-descriptor-011 | missing-providers-empty-descriptors | Web: `missingProviders([], ['gmail'])` (test `returns nothing for no descriptors (integration-descriptor-011)` in `integration-descriptor.test.ts`) | Returns `[]` |
| integration-descriptor-014 | missing-providers-empty-ids, missing-providers-order | Web: `missingProviders([{ provider: 'b' }, { provider: 'a' }, { provider: 'b' }], [])` (test `with no ids, reports every provider once, in order first seen (integration-descriptor-014)` in `integration-descriptor.test.ts`) | Returns `['b', 'a']` |
| integration-descriptor-013 | mcp-tools-absent-means-undeclared | Web fixture: `{ provider: 'p', modelAccess: {} }` (test `an empty modelAccess declares no tools (integration-descriptor-013)` in `integration-descriptor.test.ts`) | Type-checks; `modelAccess` is present; `modelAccess.mcpTools` is undefined |

Vectors 004 (`all` has no duplicates) and 007 (`INTEGRATION_DESCRIPTORS` identity) check the built-in list and belong to the [adhintegrations.ingredient.integrations.core.descriptors](cookbook:913155f7-486b-4be6-bbc8-38fede2ed3ce) ingredient; their ids are retired here. Vector 012 was a source inspection, not a test, and is now the review note below. Whether a consumer reads an absent web UI flag as false is a pending Design Decision with no requirement or vector.

**Review note (inspection, not a test)**: Reading `IntegrationDescriptor.swift` and `integration-descriptor.ts` shows no file, network or process call (`no-network-no-io`), and `provider` is the only initializer parameter without a default (Swift) or a question mark (TypeScript) (`provider-required`). Re-check by reading the two files when either changes.
## Edge Cases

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

## Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| provider | string | none (required) | Catalog provider id |
| connection | ConnectionPart? on Apple, object on web | nil / absent | Auth methods of the connection |
| sync | SyncPart? on Apple, object on web | nil / absent | Where sync runs |
| operationalUI | Bool on Apple, boolean on web | false on Apple, absent on web | Ships a UI for using the data |
| configurationUI | Bool on Apple, boolean on web | false on Apple, absent on web | Ships a UI for connecting and configuring |
| modelAccess | ModelAccessPart? on Apple, object on web | nil / absent | MCP tool names models use |
| connection.authMethods | AuthMethod list | none (required in the part) | `ConnectionPart.authMethods` on Apple (`init(authMethods:)`), `connection.authMethods` on web |
| sync.location | `backend` or `device` | none (required in the part) | Apple: the `SyncPart` case itself; web: `sync.location` |
| modelAccess.mcpTools | string list | none on Apple (required); optional on web | MCP tool names, in the order the tool source registers them |

## Deep Linking

Not applicable: the type and `missingProviders` define no URLs or routes.

## Localization

Not applicable: the sources contain no user-facing strings; descriptor values are identifiers (`gmail`, tool names).

## Accessibility Options

Not applicable: the type has no visual surface, so Reduce Motion, Increase Contrast and Differentiate Without Color have nothing to act on.

## Feature Flags

Not applicable: the sources read no flag; the `operationalUI` and `configurationUI` fields describe what an integration ships and are data, not runtime flags.

## Analytics

Not applicable: neither source emits events.

## Privacy

Not applicable: a descriptor holds provider ids, auth method names and tool names, no credentials or user data; neither source stores or transmits anything.

## Logging

Not applicable: neither source calls a logger.

## Platform Notes

- **SwiftUI**: Source files are `packages/apple/ADHIntegrations/Core/IntegrationDescriptor.swift` and the part types beside it (`ConnectionPart.swift`, `SyncPart.swift`, `ModelAccessPart.swift`). A public struct with `let` properties and a public initializer with defaults; `Sendable` and `Hashable` conformances are declared in an extension. `ConnectionPart` and `ModelAccessPart` are structs with `let` properties and initializers with no default for their one argument; `SyncPart` is a `String`-backed enum that is also `Codable`. `ConnectionPart`, `ModelAccessPart` and `IntegrationDescriptor` are not `Codable` today; these are incidental implementation details, so adding `Codable` later does not violate this ingredient. The Apple source has no counterpart to `missingProviders` (see Design Decisions). Views read it as plain data (a `ForEach` over `IntegrationDescriptor.all` needs an explicit id because the type is not `Identifiable`).
- **Compose**: Start from a Kotlin `data class IntegrationDescriptor(val provider: String, val connection: ConnectionPart? = null, val sync: SyncPart? = null, val operationalUI: Boolean = false, ...)`, with `SyncPart` as an `enum class`. Data classes give the structural equality and hashing the Swift type gets from `Hashable`; Kotlin vals are immutable like Swift `let`.
- **React/Web**: Source file is `packages/web/packages/core/src/integration-descriptor.ts`: an `interface` with optional properties and inline part shapes, plus the pure `missingProviders` using a `Set` for lookup. Keep the optional-property shape: an absent boolean is `undefined`, which differs from the Apple default of false; how consumers read it is a pending Design Decision. The web tests compare descriptors structurally (`toStrictEqual`) and the built-in constants by reference; this is a testing choice, not part of the contract.
- **AppKit / UIKit**: Same Swift source as SwiftUI; the type is UI-framework independent and `Sendable`, so it can cross actor boundaries into AppKit or UIKit controllers unchanged.
- **WinUI 3**: Port to a C# `record IntegrationDescriptor(string Provider, ConnectionPart? Connection = null, SyncPart? Sync = null, bool OperationalUI = false, bool ConfigurationUI = false, ModelAccessPart? ModelAccess = null)`. A `record` supplies the value equality and `GetHashCode` that Swift `Hashable` gives; make `ConnectionPart` and `ModelAccessPart` records too. Lists need care: a record compares `List<T>` and arrays by reference, unlike Swift array equality, so use a list type with value equality or override `Equals`. Model `SyncPart` as an `enum` (`Backend`, `Device`) and serialize with `JsonStringEnumConverter` if it crosses `System.Text.Json`. Port `missingProviders` as a static method over `IEnumerable<string>` using a `HashSet<string>` for lookup and a `List<string>` that preserves first-seen order. No XAML, `INotifyPropertyChanged` or `Windows.Storage` is needed because the type is inert data; a settings page can `x:Bind` to the record properties directly since they never change.
## Reference Implementations

| Platform | Location | Conformance |
|----------|----------|-------------|
| apple | `packages/apple/ADHIntegrations/Core/IntegrationDescriptor.swift` | confirmed (1.0.1) |
| web | `packages/web/packages/core/src/integration-descriptor.ts` | confirmed (1.0.1) |
| apple | `packages/apple/ADHIntegrations/Core/ConnectionPart.swift` | confirmed (1.0.1) |
| apple | `packages/apple/ADHIntegrations/Core/SyncPart.swift` | confirmed (1.0.1) |
| apple | `packages/apple/ADHIntegrations/Core/ModelAccessPart.swift` | confirmed (1.0.1) |

## Design Decisions

**Decision**: Apple expresses parts as dedicated types (`ConnectionPart`, `SyncPart`, `ModelAccessPart`) while web uses inline object shapes.
**Rationale**: Both sources name the same five parts. Swift gives each its own type so it carries its own conformances; the TypeScript interface keeps them inline. The shared contract is the field names and the value sets.
**Approved**: pending

**Decision**: Boolean parts default to false on Apple and are optional on web.
**Rationale**: The Swift initializer declares `operationalUI: Bool = false` and `configurationUI: Bool = false`; the TypeScript interface declares `operationalUI?: boolean`. The code and tests do not yet read an absent web flag as false, so whether a port must treat absent and false the same is open (see the decision on reading an absent web flag below).
**Approved**: pending

**Decision**: `provider` is not validated at construction.
**Rationale**: The web function `missingProviders` is documented as "Pure: the caller supplies the catalog's ids", and the catalog check lives in a test against `catalog/providers.json`. Keeping the check outside the type keeps the descriptor free of catalog I/O.
**Approved**: pending

**Decision**: Built-in descriptors are specified in the [adhintegrations.ingredient.integrations.core.descriptors](cookbook:913155f7-486b-4be6-bbc8-38fede2ed3ce) ingredient, not here.
**Rationale**: `gmailMail`, `hubMail` and the `all` list are data using this type. The vectors here use local fixture descriptors, so a change to the built-in data does not break this ingredient.
**Approved**: pending

**Decision**: The Apple module has no `missingProviders`; a misspelled Apple provider is caught only by a test in the module.
**Rationale**: The source has no Apple counterpart, and this ingredient does not require one. Adding one needs new code and a test.
**Approved**: pending

**Decision**: Whether a consumer must read an absent web `operationalUI` or `configurationUI` as false.
**Rationale**: Apple defaults both flags to false; web leaves them undefined. No code or test in this repository reads an absent flag, so a requirement that absent means false would be unbacked. Settling it needs a consumer or a helper plus a test.
**Approved**: pending
## Compliance

| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | Best Practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | passed | Best Practices |

The type is pure data with no I/O, and the part types, the descriptor lists and the catalog check each sit in their own file, so separation of concerns passes. Unit-test coverage passes: Apple tests cover the defaults, the two built-in descriptors and two fixture descriptors (`IntegrationDescriptorFixtureTests`), and checks every provider against the catalog (`ProviderCatalogTests`); web tests cover the built-ins, three fixture descriptors and every `missingProviders` case, including an empty descriptors list and an empty provider ids list (`integration-descriptor.test.ts`). No test constructs a descriptor with an empty `authMethods` or `mcpTools` list, which the type allows and no requirement constrains.

## Change History

| Version | Date | Author | Summary |
|---------|------|--------|---------|
| 1.0.3 | 2027-01-01 | Mike Fullerton | Compliance cites guideline rules in place of the retired compliance checks |
| 1.0.2 | 2026-12-03 | Mike Fullerton | Backing tests written for the vectors that had none (Phase 2); compliance updated |
| 1.0.1 | 2026-12-03 | Mike Fullerton | Initial creation, with cookr lint's convention and quality fixes; product questions recorded as pending decisions |
