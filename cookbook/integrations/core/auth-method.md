---
id: a9948e27-83f0-4d14-a988-efb6c956f83c
title: "AuthMethod"
type: ingredient
version: 1.0.3
status: review
language: en
created: 2026-12-03
modified: 2027-01-01
author: Mike Fullerton
copyright: 2026 Mike Fullerton
license: MIT
summary: "The closed set of ways an integration's connection authenticates: six copied from adhbackend's catalog union, plus device."
platforms:
  - swift
  - macos
  - ios
  - typescript
  - web
tags:
  - integrations
  - authentication
  - enum
depends-on: []
related:
  - ff90e37c-5ee1-491a-ba3f-60523ecc3dde
  - 913155f7-486b-4be6-bbc8-38fede2ed3ce
references: []
approved-by: ""
approved-date: ""
---

# AuthMethod

## Overview

`AuthMethod` names how an integration's connection authenticates. It is a closed set of seven identifiers: the six that adhbackend's `AuthMethod` union declares (`src/adh/src/integration/types.ts`, recorded in `catalog/providers.json` under `authMethods`), in that union's order, followed by `device`, which this repo adds for integrations that need no hub credential.

It is shared contract code with no behavior beyond naming. It holds no credential, token or secret; it only says which kind of credential flow a connection uses. The descriptor types ([IntegrationDescriptor](cookbook:ff90e37c-5ee1-491a-ba3f-60523ecc3dde) and the [v1 descriptors](cookbook:913155f7-486b-4be6-bbc8-38fede2ed3ce)) use it as the element type of their connection part's list of auth methods (`ConnectionPart.authMethods` in Swift, `IntegrationDescriptor.connection.authMethods` in TypeScript).

The Swift source is the `AuthMethod` enum with `String` raw values, conforming to `Sendable`, `Hashable`, `Codable` and `CaseIterable`. The TypeScript source is the `AUTH_METHODS` readonly tuple and the `AuthMethod` type derived from it.

## Behavioral Requirements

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

## Appearance

Not applicable — this is a closed set of identifiers shared across platforms, not a visual component.

## States

Not applicable — this is a closed set of identifiers shared across platforms, not a visual component. The type has no runtime state machine: every member is an immutable constant.

## Accessibility

Not applicable — this is a closed set of identifiers shared across platforms, not a visual component.

## Conformance Test Vectors

| ID | Requirements | Input | Expected | Tested |
|----|-------------|-------|----------|--------|
| auth-method-001 | catalog-prefix, member-order, enumerable | Swift: `AuthMethod.allCases` without `.device`, mapped to raw values, against `catalog/providers.json`. Test `authMethodsMatchTheCatalogUnionPlusDevice` in `ProviderCatalogTests` | Equals the catalog's `authMethods`, and `AuthMethod.allCases.last` is `.device` | yes |
| auth-method-002 | catalog-prefix, member-order, device-not-in-catalog, enumerable | TypeScript: `AUTH_METHODS.filter((m) => m !== 'device')` against `catalog/providers.json`. Test `AUTH_METHODS without 'device' equals the catalog's authMethods` in `provider-catalog.test.ts` | Equals the catalog's `authMethods`; the catalog array does not contain `device` | yes |
| auth-method-003 | member-set | On each platform, TypeScript and Swift, which must both pass: `AUTH_METHODS` (TypeScript) and the raw values of `AuthMethod.allCases` (Swift). Tests `allCasesAreTheSevenIdentifiersInOrder` in `AuthMethodTests` and `AUTH_METHODS is the seven identifiers, in order (auth-method-003)` in `auth-method.test.ts` | Exactly the seven identifiers of member-order, in that order; seven elements | yes |
| auth-method-004 | swift-raw-value | `AuthMethod.oauthInstance.rawValue`, `AuthMethod.githubApp.rawValue`. Test `rawValuesAreTheWireIdentifiers` in `AuthMethodTests` | `"oauth_instance"`, `"github_app"` | yes |
| auth-method-005 | swift-raw-value | `AuthMethod(rawValue: "plaid_link")`. Test `initFromTheWireIdentifier` in `AuthMethodTests` | `.plaidLink` | yes |
| auth-method-006 | swift-raw-value | `AuthMethod(rawValue: "plaidLink")` (the case name, not the identifier). Test `initFromTheCaseNameFails` in `AuthMethodTests` | `nil` | yes |
| auth-method-007 | swift-codable-form | Encode `AuthMethod.apiKey` with `JSONEncoder` as a top-level value (fragments allowed). Test `encodesAsItsIdentifierString` in `AuthMethodTests` | The JSON string `"api_key"` | yes |
| auth-method-008 | swift-unknown-decode | Decode the JSON string `"basic"` as `AuthMethod` with `JSONDecoder`. Test `decodingAnUnknownIdentifierThrows` in `AuthMethodTests` | Throws `DecodingError`; no member is produced | yes |
| auth-method-009 | value-semantics | `Set([AuthMethod.oauth, .oauth, .device])`. Test `equalMembersCollapseInASet` in `AuthMethodTests` | A set of two members | yes |
| auth-method-010 | ts-list-readonly | TypeScript: assign `'basic'` to a variable of type `AuthMethod`. Test `accepts a listed identifier and rejects an unlisted one at compile time (auth-method-010)` in `auth-method.test.ts` | Compile error; assigning `'device'` compiles | yes |
| auth-method-011 | ts-no-runtime-guard | TypeScript: `'basic' as AuthMethod`. Test `has no runtime guard: a cast holds any string (auth-method-011)` in `auth-method.test.ts` | Compiles and holds `'basic'` at runtime; no error is raised | yes |
| auth-method-012 | value-semantics | TypeScript: `new Set(['oauth', 'oauth', 'device'] as AuthMethod[]).size`. Test `equal members collapse in a Set (auth-method-012)` in `auth-method.test.ts` | `2` | yes |

Vectors 003 through 012 are backed by `AuthMethodTests.swift` (Swift) and `auth-method.test.ts` (TypeScript); vector 010's compile error is checked by `pnpm lint` (`tsc --noEmit`), which fails if the `@ts-expect-error` line compiles. Vector 008 relies on the standard library's `Codable` behavior for `String`-backed enums. `swift-sendable` and `no-credential-data` are checked by the compiler and by the shape of the declarations, so they have no runtime vector.

## Edge Cases

- **Empty or missing identifier**: The empty string and an absent value are not members. Swift `AuthMethod(rawValue: "")` returns `nil`; TypeScript rejects the literal `''` at compile time but has no runtime check for a string read at runtime.
- **Unlisted identifier on decode**: A Swift decode of any string outside the seven fails with a decoding error; there is no catch-all member.
- **Case and spelling variants**: Identifiers are matched exactly. `OAuth`, `oauth-instance` and `plaidLink` are not members in Swift. TypeScript does not check them at runtime.
- **Unchecked cast in TypeScript**: `value as AuthMethod` yields an unchecked string. A consumer that parses untrusted JSON gets no runtime guard from this module (ts-no-runtime-guard).
- **Boundary of the list**: The list has a fixed length of seven, with `oauth` first and `device` last. Adding a member between `github_app` and `device`, or after `device`, breaks the catalog-prefix and member-order requirements and is caught by vectors 001 and 002.
- **Catalog drift**: If adhbackend's union gains, loses or reorders a member, `catalog/providers.json` changes on the next `tools/sync_catalog.py` run, and vectors 001 and 002 fail until this list is brought back in step.
- **Concurrent access**: Not applicable. Every member is an immutable constant; Swift marks the type `Sendable`, and the TypeScript tuple is a module-level `as const` value read by single-threaded code.
- **Error states, network and offline**: Not applicable. The component performs no I/O; its only failure path is the Swift decode error under swift-unknown-decode.

## Configuration

Not applicable: the component takes no parameters, environment variables or injected dependencies; the only external input is `catalog/providers.json`, which is read by the tests, not by this code.

## Deep Linking

Not applicable: the component is a set of identifiers with no URLs or routes.

## Localization

Not applicable: the identifiers are wire values, not user-facing strings, and the component produces no text for display.

## Accessibility Options

Not applicable: the component has no visual surface, so it responds to no accessibility display option.

## Feature Flags

Not applicable: the source reads no flag; the member set is fixed at compile time.

## Analytics

Not applicable: the source emits no event.

## Privacy

Not applicable: a member is an identifier of an authentication method, not a credential, and the component stores and transmits nothing. Credentials for each method are held by other components, outside this source.

## Logging

Not applicable: the source contains no log call.

## Platform Notes

- **SwiftUI**: A SwiftUI view that lists methods iterates `AuthMethod.allCases`; any display name is the caller's, since the type provides none.
- **Compose**: Use a Kotlin `enum class AuthMethod(val wire: String)` with the identifier as a property and `entries` as the ordered list. Unlike the Swift enum, it has no automatic string `Codable`; add a `kotlinx.serialization` `@SerialName` per entry. Whether an unknown string fails to decode or maps to a fallback entry is a pending Design Decision (the Kotlin entry).
- **React/Web**: Source file: `packages/web/packages/core/src/auth-method.ts`, exported through the package's `index.ts` as `AUTH_METHODS` and `AuthMethod`. The `as const` tuple gives a string-literal union and the runtime list from one declaration. It has no runtime validator, so a port that parses untrusted JSON must add its own check (see ts-no-runtime-guard).
- **AppKit / UIKit**: The same Swift enum is used unchanged on both; nothing in it is platform-specific. A menu or picker built with `NSPopUpButton` or `UIMenu` builds its items from `AuthMethod.allCases` and supplies its own titles.
- **WinUI 3**: Define a C# `enum AuthMethod { Oauth, OauthInstance, PlaidLink, ApiKey, AppPassword, GithubApp, Device }` in declaration order, with `Device` last. Serialize with `System.Text.Json` and a `JsonStringEnumConverter` using `JsonNamingPolicy.SnakeCaseLower` (.NET 8 or later) so the wire strings match the identifiers. `JsonStringEnumConverter` rejects an unknown string with a `JsonException`, matching swift-unknown-decode. Enumerate with `Enum.GetValues<AuthMethod>()` to bind a `ComboBox.ItemsSource`; `Enum.GetValues` returns declaration order. Enums are value types and thread-safe, so no `INotifyPropertyChanged` is needed.

## Reference Implementations

| Platform | Location | Conformance |
|----------|----------|-------------|
| apple | `packages/apple/ADHIntegrations/Core/AuthMethod.swift` | confirmed (1.0.1) |
| web | `packages/web/packages/core/src/auth-method.ts` | confirmed (1.0.1) |

## Design Decisions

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
## Compliance

| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | passed | best-practices |

The component does one thing, naming the authentication methods, and holds no credential, I/O or presentation, so should-separate-ui-logic-and-data passes. Unit-test coverage passes: each platform checks the list against `catalog/providers.json`, `AuthMethodTests.swift` asserts the member list, the Swift raw values, the `Codable` form, the failure on an unknown string and set semantics, and `auth-method.test.ts` asserts the list, the type's compile-time narrowing (through `pnpm lint`), the missing runtime guard and set semantics.

## Change History

| Version | Date | Author | Summary |
|---------|------|--------|---------|
| 1.0.3 | 2027-01-01 | Mike Fullerton | Compliance cites guideline rules in place of the retired compliance checks |
| 1.0.2 | 2026-12-03 | Mike Fullerton | Backing tests written for the vectors that had none (Phase 2); compliance updated |
| 1.0.1 | 2026-12-03 | Mike Fullerton | Initial creation, with cookr lint's convention and quality fixes; product questions recorded as pending decisions |
