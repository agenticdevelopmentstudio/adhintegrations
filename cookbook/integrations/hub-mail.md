---
id: a6442464-e17d-451e-b47a-3be23a2dc753
title: "Hub Mail"
type: ingredient
version: 1.1.4
status: review
language: en
created: 2026-11-13
modified: 2027-01-01
author: Mike Fullerton
copyright: 2026 Mike Fullerton
license: MIT
summary: "Apple hub-mail mirror: pulls the hub's Gmail tables locally, typed reads, sign-out purge, send through the hub."
platforms:
  - swift
  - macos
  - ios
tags:
  - integrations
  - mail
  - sync
  - hub
depends-on:
  - eb43aec5-c57d-48c2-acc5-f3ebae99aec1/6edbc7b8-b533-4cca-b62d-74b92ce3f650
  - eb43aec5-c57d-48c2-acc5-f3ebae99aec1/355a8f54-aee5-45cd-a28d-12c3b7a3085c
  - eb43aec5-c57d-48c2-acc5-f3ebae99aec1/14ca2162-b5ec-48bb-95a0-90577e7c9810
related:
  - b3edb32d-7473-464b-acfb-c19cdd44e99e
references: []
approved-by: ""
approved-date: ""
---

# Hub Mail

## Overview

Hub Mail is how an app reads mail the ADH hub already synced from Gmail, without talking to Gmail itself. The hub's Gmail worker fills two owner-scoped tables, `integration.integration_email_messages` and `integration.integration_email_labels`, and enrolls them for app sync. `ADHIntegrationsHubMail` pulls them through the sync engine ([adhsdk.ingredient.data.sync.sync-engine](cookbook:eb43aec5-c57d-48c2-acc5-f3ebae99aec1/355a8f54-aee5-45cd-a28d-12c3b7a3085c)) and the hub sync transport ([adhsdk.ingredient.data.sync.hub-sync-transport](cookbook:eb43aec5-c57d-48c2-acc5-f3ebae99aec1/6edbc7b8-b533-4cca-b62d-74b92ce3f650)) into a local SQLite mirror of its own, then answers typed questions over it: which connections and labels there are, a page of messages under a label, one message, one thread. Sending goes the other way, through the hub's `send` integration action, so the hub's worker talks to Gmail.

It is a separate store from the direct macOS Gmail worker in `ADHIntegrationsGmail`, by design: the two never share tables, so either can be removed without touching the other. It builds for macOS and iOS; the iOS app has no Gmail code at all and reads only through this.

Four main types make it up, with supporting types beside them (`HubMailQuery`, the filter a caller hands `messages`; `HubMailSendResult`, `HubMailLabelWrite` and `HubMailSendError`, the sender's input and failure types):

- `HubMailProjection`, a `SyncMirrorProjection` that keeps the two resources in typed tables (`hub_email_messages`, `hub_email_labels`).
- `HubMailStore`, the read API over those tables, plus `applyLabels`, which writes a label change the hub has accepted into the mirror until the next pull.
- `HubMailSync`, which wires the projection, a `GRDBSyncStore` and a `SyncEngine` over one database and exposes sync-now and sign-out.
- `HubMailSender`, which sends a message, or changes a message's labels, through the hub client's generated `APIProtocol`.

## Behavioral Requirements

- **claims-two-resources**: The projection MUST claim exactly `integration.integration_email_messages` and `integration.integration_email_labels`.
- **typed-columns**: The projection MUST store each backend column under its own name in a typed column, keep JSON array and object columns (`to_addresses`, `cc_addresses`, `label_ids`, `attachments`, `color`) as JSON text, and keep `sync_version` and `deleted_at` for the store.
- **numbers-never-trap**: The projection MUST store a JSON number in an integer column only when an `Int64` holds it (a fraction truncates toward zero), and store nil for one it cannot hold (magnitude 2^63 or more, NaN, an infinity); a number in a text column MUST be written as its integer digits when it is integral and in range, else as the `Double`'s text. No pulled value may trap inside the sync's batch transaction, where a crash leaves the cursor unadvanced and repeats on every launch.
- **upsert-revives**: An upsert MUST replace the row's columns, take the change's sync version and clear `deleted_at`, so a deleted row that comes back is live again.
- **soft-delete**: A delete MUST keep the row as a tombstone with `deleted_at` set, and take the delete's sync version when it has one. The tombstone keeps its content columns; they persist on disk until the next pull replaces the row or sign-out purges it.
- **live-rows-only**: Every read MUST skip rows with `deleted_at` set or `is_deleted` true; the backend's worker sets `is_deleted` on mail Gmail removed.
- **truncate-own-tables**: Truncate MUST empty only the tables of the resources it is given.
- **connections**: `connections()` MUST return the distinct connection ids that have live messages or labels, sorted.
- **labels-by-connection**: `labels(connectionId:)` MUST return that connection's live labels, system labels first (a label whose `type` column is `system`), then by name.
- **messages-newest-first**: `messages(...)` MUST return live messages newest first by `internal_date`, then by id descending, optionally narrowed to one connection and to messages whose `label_ids` contain one label.
- **query-filters**: `messages(_ query: HubMailQuery)` MUST order and page as **messages-newest-first** does and narrow further: every label in `labelIds` MUST be on the message, at least one of `anyLabelIds` MUST be when it is non-empty, and `since`/`until` bound `internal_date` inclusively.
- **keyset-paging**: A page MUST hold at most `limit` messages (clamped to 1...500) and a `next` cursor that is non-nil exactly when more messages follow; passing it back MUST return the messages after the last one, with no repeats or gaps while the rows do not change.
- **message-by-either-id**: `message(connectionId:id:)` MUST return the connection's live message whose row id or provider (`external_id`) id is `id`, preferring a row-id match, or nil.
- **thread-oldest-first**: `thread(connectionId:threadId:)` MUST return the thread's live messages oldest first.
- **pull-only**: `HubMailSync` MUST register both resources as pull-only with the sync store, because the hub refuses pushes to worker-owned tables, and MUST pass both as the engine's `hostResources` so no other enrolled table is mirrored.
- **sign-out-purges**: `signOut()` MUST pause the engine, purge all mirrored rows, cursors and outbox entries (the mirror holds one identity's data, so nothing is scoped), then resume.
- **send-action**: `HubMailSender.send` MUST post the `send` action for the connection with `to`, `cc`, `bcc`, `subject`, `bodyText` and `bodyHtml`, and return the result's `ok`, `externalId`, `deduped` and `error`. A 200 answer carries the hub's own result: `ok` false with an `error` is a failure the hub reports in the result, while any non-200 answer throws (**send-errors**). `deduped` is true when the hub recognised a repeat of an earlier send and did not send again.
- **send-errors**: A non-200 answer MUST throw `HubMailSendError.rejected(statusCode:)`.
- **label-write-action**: `HubMailSender.modifyLabels` MUST post the `modify_labels` action for the write's connection with its provider message ids and the label ids to add and remove, return the result as `send` does, and throw `HubMailSendError.rejected(statusCode:)` on a non-200 answer.
- **local-label-write**: `applyLabels(messageIds:add:remove:)` MUST, for each row id that exists, drop every label in `remove`, append each label in `add` it lacks, and leave the row's sync version alone, so the next pull still replaces the row with the hub's copy.

## Appearance

Not applicable: these types draw nothing. The app's mail browser renders what the store returns.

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
| Empty | Before the first pull every read returns nothing. |
| Synced | Reads return the mirrored rows. |
| Signed out | `signOut` leaves the tables empty until the next identity's first pull. |

## Accessibility

Not applicable: no visual or interactive element.

## Conformance Test Vectors

| ID | Requirements | Input | Expected |
|----|-------------|-------|----------|
| hub-mail-001 | typed-columns, upsert-revives | Upsert a message with `to_addresses` `["a@x"]`, `label_ids` `["INBOX"]` | `message(id:)` returns it with `to == ["a@x"]`, `labelIds == ["INBOX"]` |
| hub-mail-002 | soft-delete, live-rows-only | Delete it with version 7 | `message(id:)` is nil; the projection's sync version is 7 |
| hub-mail-003 | upsert-revives | Upsert it again | `message(id:)` returns it |
| hub-mail-004 | live-rows-only | Upsert a message with `is_deleted` true | It is in no read |
| hub-mail-005 | messages-newest-first, keyset-paging | Five messages, limit 2 | Pages of 2, 2, 1, newest first; the last page's `next` is nil |
| hub-mail-006 | messages-newest-first | Label filter `INBOX` over messages labelled `INBOX` and `SENT` | Only the `INBOX` messages |
| hub-mail-007 | labels-by-connection | A user label "Alpha" and the system label "INBOX" | `INBOX` first |
| hub-mail-008 | thread-oldest-first | Three messages in one thread | Oldest first |
| hub-mail-009 | connections | Messages on two connections | Both ids, sorted |
| hub-mail-010 | pull-only, sign-out-purges | A scripted pull of one message and one label through `HubMailSync`, then `signOut` | After sync both read back; after sign-out, none |
| hub-mail-011 | send-action | A fake client answering ok with external id `g1` | The input names the connection and `send`, carries the fields, and the result is ok with `g1` |
| hub-mail-012 | send-errors | The fake client answers 401 | `HubMailSendError.rejected(statusCode: 401)` |
| hub-mail-013 | query-filters | `HubMailQuery` with `labelIds` `["INBOX", "Label_1"]`, then `anyLabelIds` `["Label_1", "SENT"]` | Only the message carrying both; then the messages carrying either, newest first |
| hub-mail-014 | query-filters | `since`/`until` around one of three dates | Only that message |
| hub-mail-015 | message-by-either-id | `message(connectionId: "c1", id:)` with the row id, the provider id, and another connection's row id | The message, the message, nil |
| hub-mail-016 | local-label-write | `applyLabels` adding `Label_1` and `UNREAD`, removing `INBOX`, on a message labelled `INBOX`, `UNREAD` at version 6, plus a missing id | Labels `UNREAD`, `Label_1`; version still 6; the missing id is skipped |
| hub-mail-017 | label-write-action | `modifyLabels` with message `g1`, add `Label_1`, remove `INBOX` | The path ends in `/actions/modify_labels`, the body carries `message_ids`, `add_label_ids` and `remove_label_ids`, the result is ok |
| hub-mail-018 | truncate-own-tables | Truncate with only the messages resource, with both tables holding rows | The messages table is empty; the labels table keeps its rows |
| hub-mail-019 | keyset-paging | A page with `limit` 0, then `limit` 9999, over 600 messages | 1 message; 500 messages |
| hub-mail-020 | pull-only | A `HubMailSync` over a transport that also enrolls a third resource | Only the two mail resources are mirrored, and neither is pushed |
| hub-mail-021 | label-write-action, send-errors | The fake client answers 403 to `modifyLabels` | `HubMailSendError.rejected(statusCode: 403)` |
| hub-mail-022 | send-action | The fake client answers 200 with `ok` false, `error` "quota" and `deduped` true | The result is returned, not thrown, with `ok` false, `error` "quota" and `deduped` true |
| hub-mail-023 | edge case: undated | One dated message and one with a null `internal_date` | The undated one lists last and pages by id among undated peers |
| hub-mail-024 | typed-columns | A change naming a column the projection does not know | It is ignored; the row's known columns store normally |
| hub-mail-025 | typed-columns | `label_ids` arriving as the string `["INBOX"]`, then as the array `["INBOX"]` | Both read back as `["INBOX"]`, stored once as that text and once encoded |
| hub-mail-026 | messages-newest-first | A message whose stored `label_ids` is not valid JSON, under a label filter | The message matches no label filter and the query does not fail |
| hub-mail-027 | local-label-write | `applyLabels` adding `INBOX` to a message already labelled `INBOX` | The message carries `INBOX` once |
| hub-mail-028 | soft-delete | Delete a message, then read the table directly | The row remains with `deleted_at` set and its content columns intact |
| hub-mail-029 | numbers-never-trap | Upsert a label with `messages_total` 1e19, `messages_unread` 3.7 and `parent_name` 1e19 | `messagesTotal` nil, `messagesUnread` 3, `parentName` `1e+19` |
## Edge Cases

- A message with no `internal_date` sorts after every dated message, and pages by id among its peers.
- A JSON column that arrives as a string (already encoded) is stored as that string; one that arrives as an array or object is encoded.
- A change for a column the projection does not know is ignored, so a new backend column does not break an old client.
- A `label_ids` value that is not valid JSON reads as no labels in every label filter, rather than failing the query.
- `applyLabels` skips a row id the mirror does not have, and a label both added and already present is not duplicated.
- A pulled row carries a number no `Int64` holds (1e19): the integer column stores nil and the text column the number's text, so the batch commits and the cursor advances instead of crashing at the same change on every launch.
## Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| database | `BoundedDatabase` | required | The SQLite file the mirror and the sync bookkeeping live in, apart from any direct-Gmail database. |
| transport | `any SyncTransport` | required | Usually `ADHSyncTransport(api:)`; tests pass a scripted one. |
| deviceId | `String` | required | The engine's device id. |
| client | `any APIProtocol` | required | The hub client the sender posts through. |


## Deep Linking

Not applicable: no URL is handled.

## Localization

Not applicable: no user-facing text.

## Accessibility Options

Not applicable: no visual element.

## Feature Flags

Not applicable: the app decides whether to read from the hub or from the direct worker; these types read no flag.

## Analytics

Not applicable: no event is recorded.

## Privacy

- **Data collected**: The signed-in user's mail as the hub holds it: addresses, subjects, snippets, bodies, label names and attachment metadata.
- **Storage**: A local SQLite file the host chooses, in its own container.
- **Transmission**: Pulled from the hub over HTTPS with the user's token; sends go to the hub's action route.
- **Retention**: A deleted message stays on disk as a tombstone with its content until the next pull replaces it or the user signs out, when `signOut` purges every row.

## Logging

Not applicable: these types log nothing; sync failures surface as engine events.

## Platform Notes

- **SwiftUI**: Source platform for macOS and iOS: `packages/apple/ADHIntegrations/HubMail/`, one framework built for both, over GRDB and `BoundedDatabase`. A SwiftUI or UIKit screen reads `HubMailStore` after each `pulledBatch` event.
- **Compose**: Mirror with Room or SQLDelight tables of the same columns, filled by the Kotlin sync engine; page with the same `(internal_date, id)` keyset. Send through the hub client's action call.
- **React/Web**: No local mirror: the web app reads the same two tables through the hub API and sends through the same action route.
- **AppKit / UIKit**: The macOS mail browser reads through an adapter that turns these records into the Integrations framework's mail types, so the same browser shows hub or direct mail.
- **WinUI 3**: Mirror with `Microsoft.Data.Sqlite` tables of the same columns; page with the same keyset; send through the hub client.

## Reference Implementations

| Platform | Location | Conformance |
|----------|----------|-------------|
| apple | `packages/apple/ADHIntegrations/HubMail/` | confirmed (1.1.3) |

## Design Decisions

**Decision**: The hub mirror is a separate store and framework from the direct Gmail worker.
**Rationale**: The direct path stays until the owner decides its fate, and keeping the two apart means removing either touches nothing in the other. It also lets iOS link hub mail without the macOS-only Integrations framework.
**Approved**: pending

**Decision**: Typed tables through a projection rather than the sync store's generic JSON mirror.
**Rationale**: Mail is read by connection, label, thread and date, and typed columns with indexes answer those directly instead of through JSON expressions on every row.
**Approved**: pending

**Decision**: Keyset paging on `(internal_date, id)`.
**Rationale**: A mailbox is large and grows at the top while the user scrolls; a keyset cursor neither repeats nor skips when new mail arrives, where an offset would.
**Approved**: pending

**Decision**: A label change is written into the mirror right after the hub accepts it, keeping the row's sync version.
**Rationale**: The hub's `modify_labels` action changes Gmail, not the hub's table; the worker's next run brings the new labels back. Writing them locally meanwhile keeps the UI honest, and leaving the sync version alone means the next pulled copy still wins, so the mirror never drifts from the hub for long.
**Approved**: pending

## Compliance

| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| should-collect-only-what-is-needed ([adc.guideline.implementing.security.privacy](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/29057cf0-a38b-4c35-8b8b-52e12bf54784)) | passed | privacy-and-data |

Vectors hub-mail-001 to hub-mail-017, hub-mail-023 and hub-mail-024 have a named test in `ADHIntegrationsHubMailTests`; hub-mail-018 to hub-mail-022 and hub-mail-025 to hub-mail-028 do not yet. Only the two email resources are mirrored, and sign-out purges them.

## Change History

| Version | Date | Author | Summary |
|---------|------|--------|---------|
| 1.1.4 | 2027-01-01 | Mike Fullerton | Compliance cites guideline rules in place of the retired compliance checks |
| 1.1.3 | 2026-12-03 | Mike Fullerton | Moved from adhsdk to adhintegrations: paths, module names and links to moved recipes repointed |
| 1.1.2 | 2026-11-16 | Mike Fullerton | Numbers no Int64 holds are stored without trapping (review f12) |
| 1.1.1 | 2026-11-14 | Mike Fullerton | Defined send results and deduped, the system-label rule and query-filters, tombstone retention, sign-out scope, 11 new test vectors and a partial unit-test-coverage check. |
| 1.1.0 | 2026-11-13 | Mike Fullerton | Label writes through the modify_labels action, HubMailQuery filters, lookup by either id, and the local label write |
| 1.0.0 | 2026-11-13 | Mike Fullerton | Initial creation |
