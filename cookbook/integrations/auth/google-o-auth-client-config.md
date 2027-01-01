---
id: 238f4d91-4a22-4a0d-ae4b-b4070d02b357
title: "GoogleOAuthClientConfig"
type: ingredient
version: 1.0.3
status: review
language: en
created: 2026-11-13
modified: 2027-01-01
author: Mike Fullerton
copyright: 2026 Mike Fullerton
license: MIT
summary: "Value type for the Google Desktop-app OAuth client: parses the downloaded client JSON, rejects Web clients, and re-emits the same JSON shape."
platforms:
  - swift
  - macos
tags:
  - oauth
  - google
  - gmail
  - credentials
  - parsing
depends-on: []
related:
  - aed9acc9-6340-487b-acfb-b7b13f14e59a
  - 2fa64944-9744-4d71-8fed-f785e7ce1e51
  - 351e3bf8-b137-4f59-94de-c769aa8b0666
references: []
approved-by: ""
approved-date: ""
---

# GoogleOAuthClientConfig

## Overview

`GoogleOAuthClientConfig` is the in-memory form of the Google "Desktop app" OAuth client that the user imports: the pair of `clientId` and `clientSecret` found in the client JSON that Google's console lets the user download. It is a `public struct` conforming to `Sendable` and `Equatable`, with two `public let` fields and no mutation after construction.

It has two operations. `parse(json:)` turns the downloaded file into a config, or throws `IntegrationError.invalidSettings` (the `IntegrationError` type, [adhintegrations.ingredient.integrations.model.integration-error](cookbook:351e3bf8-b137-4f59-94de-c769aa8b0666)) with a reason. `installedJSON()` turns a config back into the downloaded file's shape, so values typed into a form travel through the same import and the same `parse` checks as an uploaded file, giving one validated entry point for the OAuth client.

The type does no network, file, Keychain or logging work. Its callers use it as follows:

- `MailIntegrationService` ([adhintegrations.ingredient.integrations.service.mail-integration-service](cookbook:aed9acc9-6340-487b-acfb-b7b13f14e59a)) parses an imported file, stores the secret under `GoogleTokenProvider.clientSecretKey` in the secret store, saves the id in the provider config, and rebuilds a config from the two stored halves when a sign-in or refresh needs one.
- `GmailSettingsModel` ([adhintegrations.ingredient.integrations.gmail-settings-model](cookbook:2fa64944-9744-4d71-8fed-f785e7ce1e51)) builds a config from the two form fields (trimmed) and sends `installedJSON()` as the import payload.
- `GoogleSignInFlow` (implemented by `AppAuthGoogleSignIn`), `GoogleTokenEndpoint` (implemented by `URLSessionGoogleTokenEndpoint`) and `GoogleTokenProvider` take a config as a parameter to sign in, refresh and fetch access tokens.

## Behavioral Requirements

Data shape

- **fields**: The type MUST expose exactly two immutable string fields, `clientId` and `clientSecret`.
- **memberwise-init**: The public initializer MUST store both arguments unchanged. It MUST NOT trim, validate or reject empty strings; validation happens only in `parse(json:)`.
- **value-semantics**: The type MUST be `Equatable` with equality over both fields, and MUST be `Sendable` so a config can cross concurrency domains without isolation.

Parsing (`parse(json:)`)

- **parse-entry**: `parse(json:)` MUST be a static (type-level) operation taking the raw file bytes and returning a `GoogleOAuthClientConfig`, reporting failure as a typed error.
- **parse-json-object-required**: `parse(json:)` MUST throw a typed invalid-settings error `IntegrationError.invalidSettings("the OAuth client file is not valid JSON")` when the data does not decode as JSON or decodes to anything other than an object (an array, string or number, or empty data).
- **parse-web-client-rejected**: `parse(json:)` MUST throw `IntegrationError.invalidSettings("this is a Web application client; create a Desktop app OAuth client instead")` when the root object has no `installed` key and has a `web` key.
- **parse-installed-keys-required**: `parse(json:)` MUST throw `IntegrationError.invalidSettings("the OAuth client file has no installed.client_id and installed.client_secret")` when `installed` is missing (with no `web` key), is not an object, or lacks `client_id` or `client_secret` as a string.
- **parse-empty-values-rejected**: `parse(json:)` MUST throw the same missing-keys error when `installed.client_id` or `installed.client_secret` is an empty string.
- **parse-success**: `parse(json:)` MUST return a config whose `clientId` is `installed.client_id` and whose `clientSecret` is `installed.client_secret`, exactly as written in the file.
- **parse-extra-keys-ignored**: `parse(json:)` MUST ignore every other key in the file, in the root object and inside `installed` (for example `auth_uri`).
- **parse-installed-wins**: `parse(json:)` MUST read `installed` and ignore `web` when both keys are present, because the Web-client rejection applies only when `installed` is absent.
- **parse-no-trimming**: `parse(json:)` MUST NOT trim or otherwise alter the id or secret; a value of only whitespace is accepted because it is non-empty (see Design Decisions for why that late failure is accepted).
- **parse-error-type**: Every failure of `parse(json:)` MUST be an `IntegrationError.invalidSettings` whose associated string is the reason.
- **parse-is-pure**: `parse(json:)` MUST have no side effect and MUST NOT perform I/O.

Serialising (`installedJSON()`)

- **installed-json-shape**: `installedJSON()` MUST return JSON of exactly the form `{"installed":{"client_id":<id>,"client_secret":<secret>}}`, with no other keys.
- **installed-json-key-order**: `installedJSON()` MUST emit keys in sorted order, so equal configs produce identical output on one platform. Escaping of characters such as `/` is platform-specific, so byte equality across platforms is not required; every output MUST still decode to the same values.
- **installed-json-round-trip**: The output of `installedJSON()` MUST be accepted by `parse(json:)` and MUST yield an equal config whenever both fields are non-empty.
- **installed-json-no-validation**: `installedJSON()` MUST NOT validate the fields. A config with an empty field serialises, and its output is then rejected by `parse(json:)`.
- **installed-json-throws**: `installedJSON()` MUST be able to report a serialisation failure to the caller as a typed error rather than swallowing it. With two string values no input raises one, so no test vector applies to this requirement.

Ordering and concurrency

- **no-shared-state**: The type MUST hold no shared mutable state, so concurrent calls to `parse(json:)` and `installedJSON()` MUST NOT interfere with each other. Both are synchronous and not tied to an actor or queue.

Security of the secret

- **secret-sensitivity**: `clientSecret` is sensitive credential material. The type itself MUST NOT persist, log or transmit it; it exists only as a field value held by its owner.
- **secret-not-in-errors**: The error strings thrown by `parse(json:)` MUST NOT contain the file's contents, the client id or the client secret.
- **secret-masked-in-descriptions**: The textual descriptions of a config (`description`, `debugDescription` and a `dump`-style mirror dump) SHOULD mask `clientSecret`. The source does not yet conform; see #edge-cases/secret-printed-by-description.

## Appearance

Not applicable — this is a data type and parser for an OAuth client file, not a visual component.

## States

Not applicable — this is a stateless immutable value type, not a visual component; it has no runtime state machine.

## Accessibility

Not applicable — this is a data type and parser, not a visual component.

## Conformance Test Vectors

| ID | Requirements | Input | Expected |
|----|-------------|-------|----------|
| gocc-001 | parse-success, parse-extra-keys-ignored | `{"installed":{"client_id":"abc","client_secret":"xyz","auth_uri":"u"}}` (test `parsesInstalledClientJSON`) | Returns a config equal to `clientId` "abc", `clientSecret` "xyz" |
| gocc-002 | parse-web-client-rejected, parse-error-type | `{"web":{"client_id":"abc","client_secret":"xyz"}}` (test `rejectsWebClientJSON`) | Throws `IntegrationError.invalidSettings` with the exact reason "this is a Web application client; create a Desktop app OAuth client instead" (the existing test asserts only the error type) |
| gocc-003 | parse-installed-keys-required | `{"installed":{"client_id":"abc"}}` (test `rejectsMissingKeys`) | Throws `IntegrationError.invalidSettings` with the exact reason "the OAuth client file has no installed.client_id and installed.client_secret" (the existing test asserts only the error type) |
| gocc-004 | parse-json-object-required | `not json`, `[]` and empty data | Each throws `IntegrationError.invalidSettings("the OAuth client file is not valid JSON")` |
| gocc-005 | parse-empty-values-rejected | `{"installed":{"client_id":"","client_secret":"xyz"}}` | Throws the missing-keys message |
| gocc-006 | parse-installed-keys-required | `{"installed":{"client_id":"abc","client_secret":7}}` and `{"installed":"x"}` and `{}` | Each throws the missing-keys message |
| gocc-007 | parse-installed-wins | `{"installed":{"client_id":"a","client_secret":"b"},"web":{}}` | Returns a config with id "a" and secret "b" |
| gocc-008 | parse-no-trimming | `{"installed":{"client_id":" a ","client_secret":"b"}}` | Returns `clientId` " a " with its spaces |
| gocc-009 | installed-json-shape, installed-json-key-order | `GoogleOAuthClientConfig(clientId: "id", clientSecret: "secret").installedJSON()` | The bytes `{"installed":{"client_id":"id","client_secret":"secret"}}` |
| gocc-010 | installed-json-round-trip | `installedJSON()` of a config with id "id-1.apps.googleusercontent.com" and secret "GOCSPX-secret", fed to `parse(json:)` (test `savingTheClientFormSendsItAsInstalledJSONAndClearsTheFields`) | Returns a config equal to the original |
| gocc-011 | installed-json-no-validation | `GoogleOAuthClientConfig(clientId: "", clientSecret: "s").installedJSON()` then `parse(json:)` | `installedJSON()` returns data; `parse(json:)` throws the missing-keys message |
| gocc-012 | memberwise-init, value-semantics | Two configs built with the same two strings, one with a different secret | The first two compare equal; the third does not |
| gocc-013 | secret-not-in-errors | Two inputs: the non-JSON body `not json GOCSPX-abc`, and `{"installed":{"client_id":"","client_secret":"GOCSPX-abc"}}` | For each, the thrown reason is the fixed message for that failure and does not contain "GOCSPX-abc" |
| gocc-014 | secret-masked-in-descriptions | `"\(GoogleOAuthClientConfig(clientId: "id", clientSecret: "GOCSPX-abc"))"` (no test asserts this yet) | The text does not contain "GOCSPX-abc" (the source does not yet conform) |

Test traceability: gocc-001 to gocc-003 are the assertions of `GoogleOAuthTests` (target `ADHIntegrationsGmailTests`). gocc-010 is derived from `GmailSettingsModelTests` and the use of `installedJSON()` in `MailIntegrationServiceTests`. gocc-004 to gocc-009, gocc-011 to gocc-014 follow from the source and have no test beside it. Tests to add in `GoogleOAuthTests`: gocc-002 and gocc-003 (assert the reason, not only the type) `rejectsWebClientWithReason` and `rejectsMissingKeysWithReason`; gocc-004 `rejectsNonJSONAndNonObjectRoots`; gocc-005 `rejectsEmptyValues`; gocc-006 `rejectsWrongTypes`; gocc-007 `installedWinsOverWeb`; gocc-008 `doesNotTrimValues`; gocc-009 `installedJSONIsSortedAndShaped`; gocc-011 `installedJSONDoesNotValidate`; gocc-012 `equalityOverBothFields`; gocc-013 `errorsDoNotLeakSecret`; gocc-014 `descriptionMasksSecret`.

## Edge Cases

- **empty-or-malformed-data**: Empty data, truncated JSON or non-JSON bytes MUST throw the not-valid-JSON error. The underlying decoder error is discarded (`try?`) and replaced by that fixed message, which is lossy but still surfaced to the caller.
- **non-object-root**: A JSON array, string, number or `null` at the root MUST throw the not-valid-JSON error, because the decode is cast to a string-keyed dictionary.
- **web-client**: See #behavioral-requirements/parse-web-client-rejected.
- **both-keys**: See #behavioral-requirements/parse-installed-wins.
- **wrong-types**: See #behavioral-requirements/parse-installed-keys-required; a number, `null` or array in place of a string or object takes that path.
- **installed-null**: `"installed": null` with no `web` key MUST throw the missing-keys error; a present `null` is not treated as missing, but it fails the object cast.
- **empty-strings**: See #behavioral-requirements/parse-empty-values-rejected and #behavioral-requirements/parse-no-trimming. The form model trims before constructing a config; the type does not.
- **slash-escaping**: `installedJSON()` MAY escape a forward slash in a value as a backslash and slash pair, as `JSONSerialization` does by default. The output still decodes to the original string, so the round trip holds.
- **unicode-and-special-characters**: A value with quotes, backslashes or non-ASCII characters MUST survive the `installedJSON()` then `parse(json:)` round trip, because the JSON layer escapes and decodes them.
- **large-input**: The source sets no size limit on the data; the whole input is decoded in memory. A caller SHOULD impose a limit before calling if the file comes from an untrusted source.
- **missing-keys-message**: The single missing-keys reason names both `installed.client_id` and `installed.client_secret` even when only one is absent, empty or mistyped, because the code does not distinguish which check failed (see Design Decisions).
- **secret-printed-by-description**: Gap against #behavioral-requirements/secret-masked-in-descriptions: the struct's synthesized `description` and `dump` output includes `clientSecret`, and the source adds no masking. This is the one statement of the gap; Design Decisions and Compliance point here.
- **concurrent-calls**: Not applicable beyond `no-shared-state`: both functions are pure and the type is immutable, so there is nothing to serialise.
- **network-and-offline**: Not applicable: the type performs no network, file-system or Keychain access, so there is no unreachable dependency or offline state.
- **cancellation-and-timeout**: Not applicable: both operations are synchronous and complete without suspension, so there is nothing to cancel and no timeout exists.
- **error-text-language**: The thrown reasons are fixed English strings with no localization (see Localization).

## Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `clientId` | `String` | none (required) | The Google OAuth client ID, passed to the initializer or read from `installed.client_id` |
| `clientSecret` | `String` | none (required) | The Google OAuth client secret, passed to the initializer or read from `installed.client_secret` |
| `json` | `Data` | none (required) | The downloaded client file given to `parse(json:)` |

The type reads no environment variables, settings keys or files and has no injected dependencies. The accepted file shape is the object keyed `installed` with string members `client_id` and `client_secret`.

## Deep Linking

Not applicable: the type parses a JSON document and defines no URL, scheme or route.

## Localization

| String Key | Default (en) | Context |
|-----------|-------------|---------|
| none (hardcoded) | the OAuth client file is not valid JSON | Reason in `IntegrationError.invalidSettings` from `parse(json:)` |
| none (hardcoded) | this is a Web application client; create a Desktop app OAuth client instead | Reason for a file with `web` and no `installed` |
| none (hardcoded) | the OAuth client file has no installed.client_id and installed.client_secret | Reason for a missing, mistyped or empty id or secret |

The reasons are hardcoded English literals, not looked up through a string table. `IntegrationError.errorDescription` wraps them, also in English, as "Invalid sync settings: <reason>". The keys `installed`, `web`, `client_id` and `client_secret` are Google's file format and are not localized.

## Accessibility Options

Not applicable: the type has no visual surface, so it does not respond to Reduce Motion, Increase Contrast or Differentiate Without Color.

## Feature Flags

Not applicable: the source reads no flag, setting or build condition.

## Analytics

Not applicable: the source emits no event, metric or counter.

## Privacy

- **Data collected**: The user's own Google OAuth client ID and client secret, supplied by the user.
- **Storage**: None by this type. Persisting the secret is the caller's job: `MailIntegrationService` ([adhintegrations.ingredient.integrations.service.mail-integration-service](cookbook:aed9acc9-6340-487b-acfb-b7b13f14e59a)) (`importOAuthClient`) stores the secret in the secret store (Keychain) and the id in the provider config; neither is done here. Token lifetime and revocation belong to `GoogleTokenProvider` and `AppAuthGoogleSignIn`, not to this type.
- **Transmission**: None by this type. The values are later sent to Google's token endpoint by `URLSessionGoogleTokenEndpoint`, outside this source. `GmailSettingsModel` ([adhintegrations.ingredient.integrations.gmail-settings-model](cookbook:2fa64944-9744-4d71-8fed-f785e7ce1e51)) sends `installedJSON()` to the service as an import request.
- **Retention**: A config lives as long as its owner holds it. Deleting the stored client is the caller's responsibility (`removeProvider` in `MailIntegrationService`).

## Logging

Not applicable: the source makes no log call, and the reasons it throws carry no value from the file.

## Platform Notes

- **SwiftUI**: Source platform: Swift. The code is `packages/apple/ADHIntegrations/Gmail/Auth/GoogleOAuthClientConfig.swift` and uses only Foundation (`JSONSerialization`, `Data`). `installedJSON()` is declared `throws` and passes `.sortedKeys` to `JSONSerialization`; `parse(json:)` decodes with `try?`, discarding the decoder error. It is a `Sendable`, `Equatable` struct, so SwiftUI form models can hold it directly. The form that feeds it, `GmailSettingsModel` ([adhintegrations.ingredient.integrations.gmail-settings-model](cookbook:2fa64944-9744-4d71-8fed-f785e7ce1e51)) in the macOS target, trims the two fields before building the config.
- **Compose**: Use a Kotlin `data class` with two `val` strings for equality, and parse with `org.json.JSONObject` or `kotlinx.serialization` with `JsonObject` access. Android has no Foundation `Equatable` or `Sendable`; immutability of the `data class` gives the same thread-safety. Throw a sealed-class error carrying the reason in place of `IntegrationError.invalidSettings`. Android's `JSONObject.optString` returns an empty string for a missing key, so check key presence and type explicitly to keep the missing-key and empty-value errors distinct from success.
- **React/Web**: Use a frozen object or `readonly` interface for the two fields, and `JSON.parse` inside a try block for the not-valid-JSON case. `JSON.parse` accepts arrays and primitives, so check for a plain object before reading `installed`. Match the key presence rule: Web rejection only when `installed` is undefined and `web` is defined. Serialise with an explicit object literal built in sorted key order, since `JSON.stringify` follows insertion order; it does not escape forward slashes, which differs from the Swift output but still round-trips.
- **AppKit / UIKit**: The type is identical on both Apple UI stacks because it uses Foundation only. A UIKit or AppKit settings form should trim the entered id and secret before building the config, as `GmailSettingsModel` does, and import through `installedJSON()` so the same checks apply as for a dropped file.
- **WinUI 3**: Port to a C# `sealed record GoogleOAuthClientConfig(string ClientId, string ClientSecret)`, which gives value equality like `Equatable`. Parse with `System.Text.Json.JsonDocument.Parse` inside a try for `JsonException`, and check `JsonValueKind.Object` on the root, since `JsonDocument` accepts arrays and primitives. Test `TryGetProperty("installed", out var installed)` and `installed.ValueKind == JsonValueKind.Object`; treat `"web"` as the Web-client case only when `installed` is absent. Read members with `GetString()` after confirming `JsonValueKind.String`, and treat an empty result as missing. Throw a custom `IntegrationException` (or a result type) carrying the reason. Serialise with `Utf8JsonWriter` writing `installed`, `client_id`, `client_secret` in that order, or `JsonSerializer.Serialize` of a `SortedDictionary`; `System.Text.Json` escapes `+` and non-ASCII by default, so set `JavaScriptEncoder.UnsafeRelaxedJsonEscaping` if output close to the Swift version matters (it round-trips either way). For the form, bind two fields through a view model implementing `INotifyPropertyChanged`, use a `PasswordBox` for the secret, and keep the secret in `Windows.Security.Credentials.PasswordVault` in place of the Keychain; this type holds no storage.

## Reference Implementations

| Platform | Location | Conformance |
|----------|----------|-------------|
| apple | `packages/apple/ADHIntegrations/Gmail/Auth/GoogleOAuthClientConfig.swift` | confirmed (1.0.2) |
| web | (planned) | planned |
| android | (planned) | planned |
| windows | (planned) | planned |
| macos | `packages/apple/ADHIntegrations/Gmail/Auth/GoogleOAuthClientConfig.swift` | confirmed (1.0.2) |

## Design Decisions

**Decision**: `parse(json:)` rejects a Web client with its own message rather than the generic missing-keys message.
**Rationale**: A Web client's file has `web` where a Desktop client has `installed`, and the Desktop flow cannot use it. A specific message tells the user which client type to create. The check runs only when `installed` is absent, so a file with both keys is read as installed.
**Approved**: pending

**Decision**: `installedJSON()` re-emits the downloaded file's shape instead of a bespoke format.
**Rationale**: Values typed into a form go through the same import and the same `parse` checks as an uploaded file, so there is one validated entry point for the OAuth client.
**Approved**: pending

**Decision**: `parse(json:)` uses one missing-keys message for every missing, empty or mistyped field.
**Rationale**: The message tells the user what the file must contain. A single message keeps the error text fixed and leaks nothing from the file. It reads "and" because the file needs both values, even when only one is wrong.
**Approved**: pending

**Decision**: `installedJSON()` sorts keys.
**Rationale**: Equal configs give identical JSON on one platform, which makes the import payload deterministic for tests and comparison.
**Approved**: pending

**Decision**: The memberwise initializer does not validate, and `parse(json:)` does not trim.
**Rationale**: Validation lives in one place, the import path, and trimming lives in the form model that owns user typing. The initializer is for rebuilding a config from stored values, which `MailIntegrationService` does as is; callers building a config from a form MUST go through `installedJSON()` and `parse(json:)` so the same checks apply. A consequence is that a whitespace-only value passes `parse(json:)` and fails later at Google's token endpoint, which is accepted because the form model trims before building a config and the type does not guess what a credential looks like.
**Approved**: pending

**Decision**: `parse(json:)` collapses every decoding failure into one fixed message.
**Rationale**: The decode uses `try?`, so the decoder's detail is dropped. The message tells the user what the file must be, and no file content can leak into the error. The loss of detail is deliberate.
**Approved**: pending

**Decision**: The type holds the secret as a plain `String` and leaves storage to the caller.
**Rationale**: The type is a transient carrier between import and the token calls. `MailIntegrationService` keeps the secret in the Keychain through its secret store and only the id in the database. The redaction gap is described once, at #edge-cases/secret-printed-by-description.
**Approved**: pending

## Compliance

| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | best-practices |
| must-use-platform-secure-storage ([adc.guideline.implementing.security.secure-storage](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/926dff1a-dc12-46a4-b8c1-bdedbc142afd)) | partial | security |
| must-not-log-pii ([adc.guideline.implementing.security.sensitive-data](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/22f1ca04-2d1d-4faf-8bf0-c6abcd60802c)) | partial | security |
| must-make-user-facing-strings-localizable ([adc.guideline.implementing.internationalization.localization](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/57cbdb9d-4cf7-4a39-bdd8-99d28be983ca)) | failed | internationalization |

The type passes should-separate-ui-logic-and-data: it only parses and serialises one file shape, while storage, network and form handling sit in `MailIntegrationService`, the token types and `GmailSettingsModel`. Unit-test coverage is partial: `GoogleOAuthTests` covers a valid file, a Web client and a missing key (the last two asserting only the error type), and the form model's test covers the `installedJSON()` round trip, but no test beside the source covers invalid JSON, empty values, wrong types, both keys present or key sorting. Explicit error handling passes because every failure is a typed `invalidSettings` with a reason. Secure storage is partial because the type stores nothing itself and leaves the secret in an ordinary `String`, with the Keychain write done by its caller. must-make-user-facing-strings-localizable fails because the three error reasons are English literals with no string table. Secure log output is partial: the type logs nothing and its errors carry no file content, but it fails #behavioral-requirements/secret-masked-in-descriptions (see #edge-cases/secret-printed-by-description).
## Change History

| Version | Date | Author | Summary |
|---------|------|--------|---------|
| 1.0.3 | 2027-01-01 | Mike Fullerton | Compliance cites guideline rules in place of the retired compliance checks |
| 1.0.2 | 2026-12-03 | Mike Fullerton | Moved from adhsdk to adhintegrations: paths, module names and links to moved recipes repointed |
| 1.0.1 | 2026-11-14 | Mike Fullerton | Rewrote links to rdid form, made secret masking a SHOULD, removed Swift specifics, clarified the init decision, and added a secret-masking vector. |
| 1.0.0 | 2026-11-13 | Mike Fullerton | Initial creation |
