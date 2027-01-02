---
id: e12914f0-3a3b-4fb7-ac0c-6332de37de4f
title: "Hub Mail Bridge"
type: ingredient
version: 1.3.10
status: review
language: en
created: 2026-11-14
modified: 2027-01-02
author: Mike Fullerton
copyright: 2026 Mike Fullerton
license: MIT
summary: "Answers the mail RPC (MailRequest / MailResponse) from the hub-sourced mail mirror, so the macOS mail browser, Email App and settings panel read hub mail through the same MailClient they use for the direct Gmail worker."
platforms:
  - swift
  - macos
  - ios
tags:
  - integrations
  - mail
  - hub
  - adapter
depends-on:
  - a6442464-e17d-451e-b47a-3be23a2dc753
  - fc9671be-170c-436e-9628-892624952191
related:
  - aed9acc9-6340-487b-acfb-b7b13f14e59a
  - b3edb32d-7473-464b-acfb-c19cdd44e99e
references: []
approved-by: ""
approved-date: ""
---

# Hub Mail Bridge

## Overview

The macOS mail UI (the mail browser, the Email App and the Integrations settings panel) talks to mail through one seam: a `MailClient` built over a transport that carries an encoded `MailRequest` ([adhintegrations.ingredient.integrations.service.mail-rpc](cookbook:fc9671be-170c-436e-9628-892624952191)) and brings back a `MailResponse`. The direct Gmail worker answers that RPC inside the host app's daemon. `HubMailBridge` answers the same RPC from the hub mail mirror ([adhintegrations.ingredient.integrations.hub-mail](cookbook:a6442464-e17d-451e-b47a-3be23a2dc753)) instead, so the host switches a window between hub and direct mail by handing it a different `MailClient`, and none of the UI changes.

It lives in its own framework, `ADHIntegrationsHubMailBridge` (`packages/apple/ADHIntegrations/HubMailBridge/`), built for macOS and iOS, because it is the one place that needs both sides: the mail RPC types from `ADHIntegrationsMail` and the hub mirror from `ADHIntegrationsHubMail`. Neither of those links the other. It also uses HubAuth, HubSync, Sync, Database, the hub client, and the foundation framework `AgenticDeveloperHubSDK` (for `HTMLText`); it does not link Core or the macOS-only `ADHIntegrationsGmail`. An iOS host may read `HubMailStore` directly instead of linking it.

What it does with each request:

- **Mailbox reads** (accounts, labels, messages, one message, a thread) are answered from `HubMailStore`, mapped into the RPC's types.
- **Label writes** (modify labels, move) go to the hub's `modify_labels` integration action, and the hub's worker applies them in Gmail. The bridge then writes the same change into the local mirror, because the hub action leaves the hub's own row as it is until the worker's next sync.
- **Sync now** runs a pull.
- **Administration** (the OAuth client, signing accounts in and out, sync settings) is refused: on the hub path those are managed on the hub.

`HubMailService` keeps a bridge open while a hub identity is signed in. Its `client` is one stable `MailClient` for the app's lifetime: it answers through the current bridge when connected and refuses with a sign-in message otherwise, so windows can hold it from launch. Sign-in opens the mirror and pulls; sign-out purges it. `HubMailService.live` ties the service to a `HubAccount` over one shared session, so signing in from the accounts settings opens hub mail. `HubMailLocation` names where the mirror lives and which device id it syncs under (`Application Support/<appFolder>/hub-mail.db`, plus a UUID kept in `UserDefaults`), and `HubMailService.live(at:)` takes one, so each app states only its folder name. `MailClient.routed` (in the Mail framework, with `MailSource`) picks the direct or hub client per request, which is how a host offers a source switch.

## Behavioral Requirements

- **one-entry-point**: `respond(to:)` MUST answer every `MailRequest` with a `MailResponse` and never throw; a failure becomes `.failure(message)`, and a missing account, message or thread becomes `.notFound(message)`.
- **client-transport**: `client` MUST be a `MailClient` whose transport decodes the request with `JSONDecoder`, answers it with `respond(to:)` and encodes the response with `JSONEncoder`, the same coding the daemon transport uses.
- **provider-configured**: `providerStatus` MUST answer configured with no client id, because the OAuth client is the hub's, not the app's.
- **admin-refused**: `importOAuthClient`, `removeProvider`, `signIn`, `cancelSignIn`, `removeAccount` and `updateSettings` MUST answer `.failure` saying Gmail accounts are managed on the hub, and change nothing.
- **accounts-from-connections**: `listAccounts` MUST answer one account per connection in `HubMailStore.connections()`, in that order, with the connection id as `id`, status active, default sync settings, no error, and as `lastSyncAt` the bridge's `lastSyncAt()` (nil when none was given), so a reader polling `listAccounts` sees each completed pull.
- **account-address**: An account's `email` MUST be the address of the `from` of its newest live message labelled `SENT` (the part inside `<…>` when there is one), lowercased; with no such message it MUST be the connection id.
- **account-lookup**: An `account` argument MUST match a connection by id, else by its derived address ignoring case; no match MUST answer `.notFound("unknown account: …")`.
- **labels-mapped**: `listLabels` MUST answer the connection's labels in the store's order, each with the provider label id as `id` and its name, type, parent name and counts.
- **label-resolution**: A label argument MUST resolve to a provider label id by exact id, else by exact (case-sensitive) name, among the connection's labels, without duplicates; any other value MUST answer `.failure("unknown label: …")`.
- **messages-filtered**: `listMessages` MUST answer the connection's live messages newest first, narrowed to those carrying every label in `labels`, at least one label in `anyLabels` when it is non-empty, and an `internal_date` within `since`...`until` (inclusive) when given, a page of at most the filter's clamped `limit`.
- **opaque-cursor**: `nextCursor` MUST be set exactly when more messages follow, as an opaque string that the same filter takes back as `cursor` to continue; a cursor that does not decode MUST answer `.failure("bad cursor")`.
- **any-labels-applied**: The page MUST set `appliedAnyLabels` when `anyLabels` resolved to at least one label.
- **query-refused**: A filter with a non-blank `query` MUST answer `.failure` saying search is not available for mail read through the hub, because the mirror cannot run Gmail's search syntax and a local text match would silently misread it.
- **bodies-on-request**: Message bodies MUST be included only when asked: always for `getMessage`, per `includeBodies` for `listMessages` and `getThread`. The text body is `body_text` unless it is blank, then the HTML body read as text.
- **message-mapping**: A message MUST map with the hub row id as `id`, the provider id as `gmailId`, the thread id (empty when missing), the account's address, `from` (empty when missing), recipients, label ids and their names (a label with no known name keeps its id), subject and snippet (empty when missing, the snippet's HTML entities decoded), `internal_date` as `date` (empty when missing), the class from `MailClassifier.classify(labelIds:)`, and the attachment references decoded from the attachments JSON (none when it does not decode).
- **message-lookup**: A message id MUST match a live message of the connection by hub row id, else by provider id; no match MUST answer `.notFound("unknown message: …")`.
- **thread-lookup**: `getThread` MUST take a thread id, or a message id standing for that message's thread, and answer the thread's live messages oldest first with the thread id as `id`; neither MUST answer `.notFound("unknown thread: …")`.
- **modify-through-hub**: `modifyLabels` MUST resolve every message and label first, then post one `modify_labels` action for the connection with the messages' provider ids and the resolved add and remove ids, then write the same change into the mirror, and answer the messages as they now stand, in request order. With nothing to add or remove it MUST post nothing and answer the messages unchanged.
- **move-through-hub**: `moveMessages` MUST add `destination` and remove every label in `from`, where the labels removed are decided by `from`: a `from` that is given removes exactly those labels; a `nil` `from` removes INBOX when the destination is not INBOX; a `nil` `from` removes nothing when the destination is INBOX. A destination that is also in `from` MUST answer `.failure`. Every requested message MUST be written, in one action, even one the mirror shows already moved, because the mirror can lag Gmail and the hub's change is idempotent; every message MUST get a result naming, by label name, what was added and removed as measured against the mirror just before the write.
- **write-failure**: When the hub refuses a label write or answers a result whose `ok` is false, the bridge MUST answer `.failure` carrying that result's `error` text, or "the hub did not change the labels" when it has none, and leave the mirror unchanged.
- **mirror-write**: Writing a label change into the mirror MUST keep each row's sync version, so the next pull of that row from the hub replaces it.
- **sync-now**: `syncNow` MUST run one pull through the hub sync, for any account argument, and answer `.ok`.
- **service-stable-client**: `HubMailService.client` MUST be one `MailClient` for the service's lifetime: while connected it answers through the current bridge; otherwise every request MUST answer `.failure(HubMailService.signedOutMessage)`.
- **service-sign-in**: `signedIn()` MUST call `connect` once, build a bridge over the sync's store, set `.connected`, attach a periodic trigger when `syncInterval` is set, and pull once. A call while connected MUST do nothing; a throwing `connect` MUST set `.failed` with its message and leave the client signed out.
- **service-sign-out**: `signedOut()` MUST stop answering through the bridge at once, stop the trigger, set `.signedOut`, purge the mirror through `HubMailSync.signOut()` and stop the engine. A purge failure MUST set `.failed` saying the copy could not be cleared. Called while `.failed` with no sync, it MUST return to `.signedOut`.
- **service-purge-left-over**: `signedOut()` with no mirror open (a launch whose restore ended signed out, or a failed sign-in) MUST still open the mirror through `connect` and purge it the same way, so mail a previous launch's identity left on disk is never served to the next identity; a `connect` that throws MUST leave the status `.signedOut`.
- **service-sign-in-waits**: `signedIn()` MUST wait for a `signedOut()` purge still running before it opens the mirror, and a second `signedOut()` MUST wait for the first, so no purge ever deletes rows a newer sign-in pulled.
- **service-renews-refused-token**: while connected, the service MUST read the sync's events. On `.authRequired` it MUST call the connection's `refreshSession` and, when that returns true, pull again at once with a manual kick (the engine drops other kicks while paused for auth). When the renewal returns false, or the hub refuses the pull again before a cycle completes, it MUST set `.failed(HubMailService.authRetryMessage)`, keep answering reads from the mirror, and pull again after `authRetryDelay`. The next completed cycle (`.idle`) MUST return the status to `.connected`, and every completed cycle MUST record its time (ISO 8601 with fractional seconds) as the `lastSyncAt` the service's bridge reports. Sign-out MUST cancel the watch and any scheduled pull.
- **service-follows-session**: `follow(_:)` MUST sign in on `.signedIn`, sign out on `.signedOut`, and leave the mirror alone on `.restoring` and `.error`.
- **service-status-callback**: `onChange` MUST be called on the main actor once for every change of `status`, and never when it is set to the value it already has.
- **live-shares-session**: `HubMailService.live` MUST build one `SessionController` that both the returned `HubAccount` and the service follow, pull with the stored session's credentials, renew a refused pull's session by calling the hub client (whose middleware rotates the stored session the pulls read), and send label writes through the same client. The database MUST open on the first sign-in or the first sign-out (whichever comes first), creating its folder, and stay open.
- **live-at-location**: `HubMailService.live(at:syncInterval:)` MUST build the same session as `live(databaseURL:deviceId:syncInterval:)`, with the location's `databaseURL` and `deviceId`, `syncInterval` defaulting to 300, and the default Keychain session store and bundle sign-in configuration.
- **location-value**: `HubMailLocation` MUST carry a `databaseURL` and a `deviceId` and compare equal when both match.
- **location-app-file**: `HubMailLocation.app(_ appFolder:)` MUST put the mirror at `<Application Support>/<appFolder>/hub-mail.db`, the first Application Support directory of the user domain, in its own file apart from every other database the app keeps, so signing out purges hub mail alone. It MUST NOT create the folder; the first sign-in or sign-out does.
- **location-device-id**: `HubMailLocation.deviceId(defaults:key:)` MUST return the string stored under `key` (default `hub_mail_device_id`), or, when there is none or it is empty, make a new UUID string, store it under `key` and return it, so the same device keeps one id and the hub resumes its cursor. `app(_:defaults:deviceIdKey:fileManager:)` MUST take its `deviceId` from this rule, from `UserDefaults.standard` unless told otherwise.
- **routed-client**: `MailClient.routed(_:)` MUST call its picker for every request and send that request through the client it returns, so a source switch takes effect on the next request.

## Appearance

Not applicable: the bridge draws nothing. The mail browser renders what it answers.

- **Corner radius**: Not applicable: no visual element.
- **Padding**: Not applicable: no visual element.
- **Font**: Not applicable: no visual element.
- **Background**: Not applicable: no visual element.
- **Foreground/Text**: Not applicable: no visual element.
- **Border**: Not applicable: no visual element.
- **Shadow**: Not applicable: no visual element.
- **Min/Max size**: Not applicable: no visual element.

## States

| State | Behavior |
|-------|----------|
| Empty mirror | Accounts and labels are empty lists; every account lookup is not found. |
| Synced | Reads answer from the mirrored rows. |
| Label write pending | Between the action and the worker's next sync, the mirror holds the bridge's own write. |
| Service signed out | Every request answers the sign-in message. |
| Service failed | Requests answer the sign-in message; settings show the failure. |

## Accessibility

Not applicable: no visual or interactive element.

## Conformance Test Vectors

| ID | Requirements | Input | Expected |
|----|-------------|-------|----------|
| hub-mail-bridge-001 | provider-configured | `providerStatus` | configured, no client id |
| hub-mail-bridge-002 | admin-refused | `signIn`, `cancelSignIn`, `removeProvider`, `removeAccount`, `updateSettings`, `importOAuthClient` | each `.failure`; the mirror is unchanged |
| hub-mail-bridge-003 | accounts-from-connections, account-address | Connection `c1` with a SENT message from `Me <Me@X.com>`, connection `c2` with none | accounts `c1` (`me@x.com`) and `c2` (`c2`), active |
| hub-mail-bridge-004 | account-lookup | `listLabels` for `ME@x.com`, then for `nobody` | the labels of `c1`; then not found |
| hub-mail-bridge-005 | labels-mapped | Labels `INBOX` (system) and `Label_1` "Work" | `INBOX`, then `Label_1` named "Work" |
| hub-mail-bridge-006 | messages-filtered, label-resolution | Filter `labels: ["Work"]` over messages with and without `Label_1` | only the `Label_1` messages |
| hub-mail-bridge-007 | messages-filtered, any-labels-applied | `anyLabels: ["INBOX", "SENT"]` | messages carrying either, `appliedAnyLabels` true |
| hub-mail-bridge-008 | messages-filtered | `since`/`until` around one of three dates | only that message |
| hub-mail-bridge-009 | opaque-cursor | Three messages, limit 2, then the cursor back | 2 then 1, the second page's cursor nil |
| hub-mail-bridge-010 | opaque-cursor | Cursor `"zzz"` | `.failure("bad cursor")` |
| hub-mail-bridge-011 | query-refused | `query: "from:a"` | `.failure`; `query: "  "` lists normally |
| hub-mail-bridge-012 | label-resolution | `labels: ["Nope"]` | `.failure("unknown label: Nope")` |
| hub-mail-bridge-013 | bodies-on-request, message-mapping | `getMessage` by provider id for a message with only an HTML body | the hub row id, the provider id, the label names, the HTML read as text |
| hub-mail-bridge-014 | bodies-on-request | `listMessages` without `includeBodies` | no bodies |
| hub-mail-bridge-015 | thread-lookup | `getThread` by a message id of a three-message thread | the three, oldest first, `id` the thread id |
| hub-mail-bridge-016 | modify-through-hub, mirror-write | Add "Work", remove `INBOX` on one message | one write with the provider id, `["Label_1"]`, `["INBOX"]`; the answer and a re-read show the new labels; the row's sync version is unchanged |
| hub-mail-bridge-017 | modify-through-hub | Nothing to add or remove | no write; the message unchanged |
| hub-mail-bridge-018 | move-through-hub | Move two messages, one already in "Work" and out of INBOX, to "Work" | one write for both messages; results name `Work` added and `INBOX` removed for the other, nothing for the first |
| hub-mail-bridge-019 | move-through-hub | Move to INBOX from `["INBOX"]` | `.failure` |
| hub-mail-bridge-020 | write-failure | The writer throws | `.failure` with its message; the mirror unchanged |
| hub-mail-bridge-021 | sync-now | `syncNow(account: nil)` | the pull ran once; `.ok` |
| hub-mail-bridge-022 | client-transport | `MailClient` from `client` calls `accounts()` | the same accounts as `listAccounts` |
| hub-mail-bridge-023 | service-stable-client | A service never signed in calls `accounts()` | `MailClientError.remote(signedOutMessage)`; status `.signedOut` |
| hub-mail-bridge-024 | service-sign-in, service-status-callback | `signedIn()` over one pulled message, through a client taken before sign-in | status `.connected`, one `onChange`, accounts `c1` |
| hub-mail-bridge-025 | service-sign-out | `signedIn()` then `signedOut()` | status `.signedOut`; requests refused again; the store has no connections |
| hub-mail-bridge-026 | service-sign-in | `signedIn()` twice | `connect` called once |
| hub-mail-bridge-027 | service-sign-in, service-sign-out | `connect` throws | status `.failed`; requests refused; `signedOut()` returns to `.signedOut` |
| hub-mail-bridge-028 | service-follows-session | `follow(.restoring)`, sign in, `follow(.error)`, `follow(.signedOut)` | `.signedOut`, `.connected`, still `.connected` with accounts readable, `.signedOut` |
| hub-mail-bridge-029 | routed-client | A routed client over a direct stub and a connected service, switched between requests | the stub's empty accounts, then `c1` |
| hub-mail-bridge-030 | location-app-file | `HubMailLocation.app("AppName", defaults: suite)` | file name `hub-mail.db`, in a folder named `AppName`, directly under the user's Application Support directory |
| hub-mail-bridge-031 | location-device-id | `deviceId(defaults:)` twice on an empty suite, then `app("AppName", defaults:)` | one non-empty id, stored under `hub_mail_device_id`, returned each time and by `app` |
| hub-mail-bridge-032 | location-device-id | `""` stored under `custom`, then `deviceId(defaults:key: "custom")` | a new non-empty id, now stored under `custom` |
| hub-mail-bridge-033 | one-entry-point | Derived: a request whose handling throws inside the bridge (the writer throws), and a request for an unknown message | `respond(to:)` returns `.failure` for the first and `.notFound` for the second; neither throws |
| hub-mail-bridge-034 | message-lookup | Derived: `getMessage` by hub row id, then by provider id, then by `"zzz"` | the same message twice; then `.notFound("unknown message: zzz")` |
| hub-mail-bridge-035 | live-shares-session | Derived: `HubMailService.live` over a fake session store | the returned `HubAccount` and the service follow one `SessionController`; the database file does not exist until the first sign-in or sign-out, then its folder is created and it stays open |
| hub-mail-bridge-036 | live-at-location | Derived: `live(at: location)` and `live(databaseURL:deviceId:)` with the location's two values | both build the same session; `syncInterval` is 300 when not passed |
| hub-mail-bridge-038 | service-purge-left-over | One service signs in and pulls `c1`, then is dropped without signing out; a second service over the same database follows `.signedOut` | status `.signedOut`; the store has no connections |
| hub-mail-bridge-039 | service-sign-in-waits | While connected, `signedOut()` and `signedIn()` run concurrently, each with one message to pull | status `.connected`; accounts `c1` |
| hub-mail-bridge-040 | service-renews-refused-token | The first pull is refused with `.unauthorized`, the second returns message `m1` for `c1`; `refreshSession` returns true | `refreshSession` called once; accounts `c1`; status `.connected` |
| hub-mail-bridge-041 | service-renews-refused-token | The first pull is refused with `.unauthorized`, the second returns `m1` for `c1`; `refreshSession` returns false; `authRetryDelay` 50 ms | statuses `.connected`, `.failed(authRetryMessage)`, `.connected`; accounts `c1` |
| hub-mail-bridge-042 | accounts-from-connections | Connection `c1`; a bridge whose `lastSyncAt` answers `2026-11-16T10:00:00.000Z` | account `c1` has that `lastSyncAt` |
| hub-mail-bridge-043 | service-renews-refused-token | Sign in and pull `m1` for `c1`, then pull again with no changes | the account's `lastSyncAt` is set after the first pull and moves after the second |
| hub-mail-bridge-037 | location-value | Derived: two `HubMailLocation` values with the same `databaseURL` and `deviceId`, then one with a different `deviceId` | the first two compare equal; the third does not |

## Edge Cases

- A `from` with no angle brackets is used whole, trimmed and lowercased.
- Two connections that derive the same address both list; a lookup by that address takes the first in connection order, and a lookup by id is always exact.
- A message id that matches no live row is not found; the bridge cannot read Gmail directly, so a message the hub has not synced is not reachable.
- A label change written into the mirror is replaced by the hub's row on the next pull that carries it; until the worker syncs, a pull that carries an older copy of the row puts the old labels back; the Design Decisions record this as deliberate prudent debt.
- An id stored under the device-id key that is empty is treated as missing and replaced, so a blank value never reaches the hub as a device id.
- Two apps that share one `UserDefaults` and one key share one device id; an app wanting its own passes a different `deviceIdKey`.
- Deleting the defaults loses the device id, so the next launch is a new device to the hub and starts a new cursor.
- A launch whose restore ends signed out finds the mirror the previous launch's identity left on disk (the app quit while signed in); `signedOut()` opens it and purges it, so a different identity signing in next never reads that mail.
- The app stays signed in past the access token's lifetime: the next pull is refused, the engine pauses for auth and drops its periodic kicks, and the service renews the session and pulls again. While the hub cannot be reached to renew, the status says new mail is not arriving and the service tries again every `authRetryDelay`; a refresh token the hub rejects signs the user out instead.
- A sign-in that arrives while a sign-out is still purging waits for the purge, then opens the mirror; otherwise the purge would delete the rows the new identity had just pulled.
- `HubMailLocation.app(_:)` only names the file; a folder that does not exist yet is created when the database first opens, on sign-in or on a sign-out purge.
- The background sync pulls new mail while the mail browser is open: the browser polls `listAccounts` and reloads when `lastSyncAt` moves, so the hub bridge reports the time of each completed pull rather than nil, which would never move.
- A message archived here, moved back to the inbox in Gmail on the web, then archived here again before the next pull: the mirror still shows it archived, so the move writes it anyway rather than trusting the mirror, and Gmail archives it.
## Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| store | `HubMailStore` | required | The mirror the bridge reads and writes label changes into. |
| writeLabels | `@Sendable (HubMailLabelWrite) async throws -> Void` | required | Posts one `modify_labels` action; production passes `HubMailSender.modifyLabels`. |
| syncNow | `@Sendable () async -> Void` | required | Runs one pull; production passes `HubMailSync.syncNow`. |

`HubMailService`:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| syncInterval | `TimeInterval?` | 300 in the initializer, `live(databaseURL:deviceId:syncInterval:...)` and `live(at:syncInterval:)` alike | Seconds between background pulls; nil for none, in which case no trigger is attached (the `syncNow` request still pulls). |
| connect | `@MainActor () throws -> Connection` | required | Builds the sync and label writer for the identity that just signed in. |

`HubMailLocation`:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| databaseURL | `URL` | required | The mirror's database file. |
| deviceId | `String` | required | The stable device id the sync cursor is filed under. |
| appFolder | `String` | required for `app(_:)` | The folder under Application Support that holds `hub-mail.db`. |
| defaults | `UserDefaults` | `.standard` | Where `app(_:)` and `deviceId(defaults:)` keep the device id. |
| deviceIdKey | `String` | `HubMailLocation.defaultDeviceIdKey` (`hub_mail_device_id`) | The defaults key `app(_:defaults:deviceIdKey:fileManager:)` stores the device id under. |
| key | `String` | `HubMailLocation.defaultDeviceIdKey` (`hub_mail_device_id`) | The same defaults key, as `deviceId(defaults:key:)` names its parameter. |
| fileManager | `FileManager` | `.default` | Supplies the Application Support directory for `app(_:)`. |

`HubMailService.live(at:syncInterval:)` takes a `HubMailLocation` and `syncInterval` (default 300), and uses the defaults below.

`HubMailService.live(databaseURL:deviceId:syncInterval:sessionStore:configuration:)` defaults `sessionStore` to the Keychain store `HubAccount.live` uses (`adh.api`) and `configuration` to `.fromBundle()`.

Shared location rules: `HubMailLocation` (`packages/apple/ADHIntegrations/HubMailBridge/HubMailLocation.swift`) holds the database location and device-id rules once for every macOS and iOS app that hosts the bridge, so none repeats them: `Application Support/<appFolder>/hub-mail.db` and a UUID kept in `UserDefaults`. It uses only Foundation, so it behaves the same on both platforms. `live(at:)` lives in `HubMailService+Live.swift`.

## Deep Linking

Not applicable: no URL is handled.

## Localization
Two strings reach the user and MUST be localizable: `HubMailService.signedOutMessage` (what every request answers while signed out) and the purge-failure status "The hub mail copy could not be cleared: ..." that the settings show. The other failure messages (`unknown account`, `unknown label`, `bad cursor`, the search refusal) are the RPC's developer-facing reasons, in English like the direct service's.

## Accessibility Options

Not applicable: no visual element.

## Feature Flags

Not applicable: the host chooses between the bridge's client and the daemon's.

## Analytics

Not applicable: no event is recorded.

## Privacy

- **Data collected**: None of its own: it reads the hub mail mirror and passes label changes to the hub.
- **Storage**: Writes label changes into the mirror the host already keeps. `HubMailLocation` also stores one generated device UUID in `UserDefaults` (key `hub_mail_device_id` unless told otherwise), which the hub files the sync cursor under.
- **Transmission**: Label writes go to the hub's action route through the host's hub client.
- **Retention**: The mirror is kept while a hub identity is signed in and is purged when it signs out (`service-sign-out`); a failed purge is reported, not hidden. The device id persists until the app's defaults are deleted.

## Logging
The bridge logs nothing; failures are answered to the caller. `HubMailService` logs a failed connect and a failed purge at error level (subsystem `com.agenticdevelopmentstudio.hubmail`, category `service`), with the error message public and no mail content.

## Platform Notes
- **SwiftUI**: An iOS or macOS SwiftUI host uses the same Swift framework, `ADHIntegrationsHubMailBridge`, which builds for both. An iOS host may read `HubMailStore` directly, or link the bridge when it wants the same `MailClient` seam as macOS.
- **AppKit / UIKit**: Source platform: `packages/apple/ADHIntegrations/HubMailBridge/`, built for macOS and iOS. It depends on the Mail, HubMail, HubAuth, HubSync, Sync and Database frameworks, the hub client, and the foundation framework `AgenticDeveloperHubSDK` (for `HTMLText`); it does not depend on Core or Integrations. The host builds `HubMailService.live(at: .app("<AppFolder>"))` once at launch (or `live(databaseURL:deviceId:)` when it keeps the file elsewhere), shows its `account` in the accounts settings, calls `start()` so a stored login reconnects, and hands `MailClient.routed { source == .hub ? live.service.client : daemonClient }` to the mail browser and the Email App. The Integrations settings panel keeps the daemon's client, because it administers the direct worker.
- **Compose**: Not applicable: an Android client reads its mirror directly, as iOS does.
- **React/Web**: Not applicable: the web app reads the hub API directly and has no local RPC.
- **WinUI 3**: Translate the bridge as a C# service that owns the hub session, a sync loop over `/v1/sync/pull` into a local SQLite mirror, and an `IMailClient` implementation over that mirror; the host routes the mail UI between it and any direct client by source, as `MailClient.routed` does here. The database path goes under `LocalApplicationData/<AppFolder>/hub-mail.db` and the device id is a GUID kept in app settings.

## Reference Implementations

| Platform | Location | Conformance |
|----------|----------|-------------|
| apple | `packages/apple/ADHIntegrations/HubMailBridge/` | confirmed (1.3.7) |

## Design Decisions

**Decision**: Answer the existing mail RPC rather than give the UI a second, hub-shaped API.
**Rationale**: The mail browser, Email App and settings panel already speak `MailClient`; one adapter at the transport seam switches all three, and the UI keeps one code path while the direct worker still exists.
**Approved**: pending

**Decision**: A separate framework, built for macOS and iOS, rather than putting the bridge in Mail or HubMail.
**Rationale**: Mail holds the RPC types and HubMail holds the mirror; either holding the bridge would make one link the other. A third framework keeps both deletable on their own, which matters while the owner decides the direct path's fate.
**Approved**: pending

**Decision**: Write label changes into the mirror after the hub accepts them.
**Rationale**: The hub's action changes Gmail but not the hub's row, so without a local write the browser would show the old labels until the worker's next sync and the next pull. Keeping the sync version lets that pull replace the local write.
**Approved**: pending

**Decision**: Refuse search instead of matching text locally.
**Rationale**: Callers send Gmail search syntax (`from:`, `label:`, quoted phrases); a substring match would answer something different with no sign that it did.
**Approved**: pending

**Decision**: One stable client from `HubMailService`, swapped underneath on sign-in and sign-out.
**Rationale**: Windows take a `MailClient` when they open and keep it. A client that answers "sign in first" while signed out, and the mirror once signed in, means no window has to be told about a sign-in.
**Approved**: pending

**Decision**: Sign-out purges the mirror; `.restoring` and `.error` do not.
**Rationale**: A departing identity's mail must not stay readable on the machine. A failed refresh or a launch-time restore says nothing about who is signed in, so purging there would throw away mail for a user who is still signed in.
**Approved**: pending

**Decision**: `MailClient.routed` and `MailSource` live in the Mail framework, beside `MailClient`.
**Rationale**: The router reaches the client's private transport, and the source names belong to the mail RPC, not to the hub. An app picks a source without linking anything new.
**Approved**: pending

**Decision**: Deliberate prudent debt: accept that a stale pull can briefly put old labels back over a label change the bridge wrote into the mirror.
**Rationale**: The hub's action changes Gmail, not the hub's row, so until the worker syncs, a pull that carries an older copy of the row replaces the local write. The window is short and the next pull corrects it, so the bridge does not hold back or re-apply writes. Retire it when the hub's action updates its own row, so a pull can never carry the old labels, or when the stale window shows up in a test or a user report.
**Approved**: pending

## Compliance

| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |

Vectors 001 to 032 have a named test in `ADHIntegrationsHubMailBridgeTests`; vectors 033 to 037 are derived from the requirements and have no test yet, so must-unit-test-business-logic is partial.

## Change History

| Version | Date | Author | Summary |
|---------|------|--------|---------|
| 1.3.10 | 2027-01-02 | Mike Fullerton | The direct Gmail worker runs in the host app's daemon, which the recipe no longer names |
| 1.3.9 | 2027-01-01 | Mike Fullerton | Compliance cites guideline rules in place of the retired compliance checks |
| 1.3.8 | 2026-12-03 | Mike Fullerton | Repointed the source and test paths the move left at adhsdk locations to their real paths under packages/apple/ADHIntegrations, and named the modules they live in |
| 1.3.7 | 2026-12-03 | Mike Fullerton | Moved from adhsdk to adhintegrations: paths, module names and links to moved recipes repointed |
| 1.3.6 | 2026-11-16 | Mike Fullerton | A move writes every message, not only those the mirror shows changing (review f11) |
| 1.3.5 | 2026-11-16 | Mike Fullerton | Hub accounts report the last completed pull as lastSyncAt (review f6) |
| 1.3.4 | 2026-11-16 | Mike Fullerton | A refused pull token is renewed and the pull retried (review f2) |
| 1.3.3 | 2026-11-16 | Mike Fullerton | Sign-out purges a mirror a previous launch left; a sign-in waits for a running purge |
| 1.3.2 | 2026-11-14 | Mike Fullerton | Defined the not-ok write failure and restated the move rule as separate cases, split the device-id key row, gave syncInterval its default per entry point, recorded the stale-pull label gap as prudent debt, added vectors 033 to 037 and marked unit-test-coverage partial, stated retention and the persisted device id in Privacy, marked two strings user-facing, renamed the States column, replaced hardcoded app names, moved the shared location rules into Configuration, unified the Email App name, and fixed blank lines before headings. |
| 1.3.1 | 2026-11-14 | Mike Fullerton | WinUI 3 translation guidance |
| 1.3.0 | 2026-11-14 | Mike Fullerton | Describes HubMailLocation and live(at:) |
| 1.2.0 | 2026-11-14 | Mike Fullerton | HubMailBridge now builds for macOS and iOS on the Mail framework, no longer depending on Core or Integrations |
| 1.1.0 | 2026-11-13 | Mike Fullerton | HubMailService keeps the bridge open across sign-in and purges on sign-out; MailClient.routed and MailSource switch a window's source |
| 1.0.0 | 2026-11-14 | Mike Fullerton | Initial creation |
