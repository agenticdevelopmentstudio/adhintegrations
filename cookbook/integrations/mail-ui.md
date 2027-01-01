---
id: aaaaf2b4-f7b8-4732-8376-91edb6a9dd60
title: "Mail UI"
type: ingredient
version: 1.0.2
status: review
language: en
created: 2026-12-03
modified: 2027-01-01
author: mfullerton
copyright: 2026 mfullerton
license: MIT
summary: "The web mail browser: a framework-free MailBrowserModel over any DesktopMailClient and a React MailBrowserView showing accounts, messages and the chosen message."
platforms:
  - typescript
  - web
tags:
  - integrations
  - mail
  - ui
  - web
depends-on: []
related:
  - b3edb32d-7473-464b-acfb-c19cdd44e99e
  - 6b0f3c52-8e47-4d1a-9a35-2f7c1d9e4a60
references: []
approved-by: ""
approved-date: ""
---

# Mail UI

## Overview

`@adh-integrations/mail-ui` (`packages/web/packages/mail-ui/`) is the mail browser a web host shows for a signed-in customer's mail: a list of accounts, the selected account's messages and the selected message, side by side. It has two parts and a public surface:

- `MailBrowserModel` (`mail-browser-model.ts`) holds the state and every action. It has no framework dependency. The source comment describes it as "One window's mail browser: accounts, the selected account's messages, the selected message."
- `MailBrowserView` (`mail-browser-view.tsx`) is a React component that reads a model through `useSyncExternalStore` and calls it. The Email App puts one in each window, and a host page can show one on its own.
- `index.ts` exports the types `DesktopMailAccount`, `DesktopMailClient`, `DesktopMailMessage`, `DesktopMailMessageSummary` and `MailBrowserState`, the values `INITIAL_MAIL_BROWSER_STATE`, `MAIL_BROWSER_PAGE_SIZE` and `MailBrowserModel`, and the component `MailBrowserView`.

The model reads mail only through `DesktopMailClient`, an interface of four calls: `accounts()`, `messages(account, limit?)`, `message(account, id)` and `refresh()`. [adhintegrations.ingredient.integrations.hub-mail-web-client](cookbook:6b0f3c52-8e47-4d1a-9a35-2f7c1d9e4a60) (`HubMailClient` from `@adh-integrations/hub-mail`) satisfies it structurally, so this package takes no runtime dependency on it, and any other mail source can stand in. The `Desktop*` type names and the `--desktop-*` CSS variables are the names the code uses.

The model partly mirrors the Swift `MailBrowserModel` ([adhintegrations.ingredient.integrations.mail.mail-browser-model](cookbook:b3edb32d-7473-464b-acfb-c19cdd44e99e)): both hold accounts, the selected account's messages and the open message behind a single object the view only reads and calls. The web model is smaller: it has no mailboxes or labels, no paging beyond one fixed page, no `hasMore`, and it does not mark a message read. Both supersede stale loads with generation counters (`listGeneration` and `messageGeneration` in the Swift model, `#listGeneration` and `#messageGeneration` here). See Platform Notes.

## Behavioral Requirements

- **client-contract**: `DesktopMailClient` MUST consist of `accounts()`, `messages(account, limit?)`, `message(account, id)` (which may resolve to null) and `refresh()`, each returning a promise.
- **hub-mail-structural-fit**: A `HubMailClient` from `@adh-integrations/hub-mail` MUST be assignable to `DesktopMailClient` with no adapter.
- **initial-state**: `INITIAL_MAIL_BROWSER_STATE` MUST be frozen with `loading` false, `error` null, empty `accounts`, `selectedAccount` null, empty `messages`, `selectedMessageId` null, `message` null, `messageStatus` "idle" and `messageError` null.
- **page-size**: The model MUST request each account's messages with a limit of 200, the value of `MAIL_BROWSER_PAGE_SIZE`.
- **reload-sequence**: `reload` MUST call `refresh()`, then `accounts()`, then `messages()` for the selected account.
- **reload-default-account**: When no account is selected, `reload` MUST select the first account returned.
- **reload-keeps-account**: When the selected account is still in the returned accounts, `reload` MUST keep it selected.
- **reload-account-gone**: When the selected account is not in the returned accounts, `reload` MUST select the first returned account, or set `selectedAccount` to null when none is returned.
- **reload-loading-flag**: `reload` MUST set `loading` to true and `error` to null when it starts, and MUST set `loading` to false when its messages arrive.
- **reload-keeps-lists-while-loading**: `reload` MUST NOT clear `messages`, `selectedMessageId` or `message` when it starts.
- **select-account**: `selectAccount` MUST set `selectedAccount`, empty `messages`, and set `selectedMessageId` and `message` to null, `messageStatus` to "idle" and `messageError` to null before loading that account's messages.
- **select-account-same**: `selectAccount` MUST do nothing when the account is already selected and its last list load did not fail.
- **select-account-retry**: `selectAccount` MUST reload the account's messages, as for a newly chosen account, when it is already selected and `error` is set, so choosing a failed account again retries it.
- **select-message**: `selectMessage` MUST set `selectedMessageId`, set `message` to null, `messageStatus` to "loading" and `messageError` to null, then load the full message for the selected account.
- **message-status**: When the load answers, the model MUST set `message` and `messageStatus` "loaded" for a message, and `messageStatus` "missing" when the client resolves to null.
- **select-message-clear**: `selectMessage(null)` MUST clear `selectedMessageId` and `message`, set `messageStatus` to "idle" and `messageError` to null, and MUST NOT call the client.
- **message-selection-survives-list**: After a message list loads, the model MUST keep `selectedMessageId` and `message` only when the id is in the new list, and otherwise MUST set both to null, `messageStatus` to "idle" and `messageError` to null.
- **stale-list-ignored**: A list load (`reload` or `selectAccount`) MUST NOT change state when a newer list load has started since it began.
- **stale-message-ignored**: A message load MUST NOT change state when a newer `selectMessage`, a `selectAccount` or a `cancel` has happened since it began.
- **cancel**: `cancel()` MUST stop every load in flight from changing state and MUST set `loading` to false when it was true. When it interrupts a message load (`messageStatus` "loading") it MUST clear the selection, `message` and `messageError` and set `messageStatus` to "idle", so a remounted view does not inherit a stuck "Loading…".
- **errors-in-state**: A failure in `refresh`, `accounts` or `messages` MUST be reported in `state.error`, a failure in `message` in `state.messageError` (with `messageStatus` "failed") and never in `state.error`, and none MUST be thrown to the caller.
- **list-failure-stops-loading**: When a list load fails and is current, the model MUST set `loading` to false.
- **sign-in-error**: A failure whose `status` is 401 or 403 MUST set `error` to "Sign in again to read your mail."
- **error-message**: A failure that is an `Error` with another status MUST set the error text to its message, and a failure that is not an `Error` MUST set it to "Mail could not be loaded." The same texts apply to `messageError`, including the sign-in text for a 401 or 403.
- **subscribe-notify**: `subscribe` MUST call the listener after every state change and MUST return a function that stops the calls.
- **view-landmarks**: The view MUST render a navigation landmark labelled "Mail accounts", a region labelled "Messages" and an article labelled "Message".
- **view-loads-on-show**: The view MUST call `model.reload()` when it first shows, and again when given a different model, and MUST call `model.cancel()` when it unmounts or its model changes.
- **view-account-rows**: The view MUST render one button per account labelled with the account's email.
- **view-account-current**: The view MUST set `aria-current="true"` on the selected account's button and MUST omit the attribute on the others.
- **view-account-click**: Clicking an account button MUST call `model.selectAccount` with that account's id.
- **view-no-accounts**: The view MUST show "No mail accounts are connected. Connect Gmail on the hub to read it here." when `accounts` is empty and `loading` is false.
- **view-message-rows**: The view MUST render one button per message showing the sender, the subject and the snippet, in that order.
- **view-message-fallbacks**: A message row MUST show "(unknown sender)" for a null sender, "(no subject)" for a null subject and nothing for a null snippet.
- **view-message-current**: The view MUST set `aria-current="true"` on the selected message's button and MUST omit the attribute on the others.
- **view-message-click**: Clicking a message button MUST call `model.selectMessage` with that message's id.
- **view-list-loading**: The view MUST show "Loading…" in the Messages region while `loading` is true and `messages` is empty.
- **view-error-alert**: The view MUST show `state.error` in an element with `role="alert"` in the Messages region, and MUST show nothing there when `error` is null.
- **view-reader-prompt**: The reader MUST show "Select a message to read it." when no message is selected.
- **view-reader-loading**: The reader MUST show "Loading…" only while `messageStatus` is "loading".
- **view-reader-missing**: The reader MUST show "This message no longer exists." when `messageStatus` is "missing".
- **view-reader-failed**: The reader MUST show `messageError` in an element with `role="alert"` when `messageStatus` is "failed".
- **view-reader-content**: The reader MUST show the subject as a level-2 heading, the line "From: " plus the sender, a "To: " line of the recipients joined with ", ", and the body text.
- **view-reader-fallbacks**: The reader MUST show "(no subject)" for a null subject and "(unknown sender)" for a null sender.
- **view-reader-to-omitted**: The reader MUST omit the "To:" line when `to` is empty.
- **view-reader-date**: The reader MUST show the date through `toLocaleString` only when `date` is non-empty, and MUST omit the line otherwise.
- **view-reader-body-fallback**: The reader MUST show `bodyText`, else `snippet`, else an empty string, preserving line breaks.
- **view-theme-variables**: The view MUST take the pane separator colour from `--desktop-separator`, the error colour from `--desktop-error` and the selected-row background from `--desktop-selection`.
- **view-theme-fallbacks**: Each of those three `var()` references MUST carry a fallback (separator `rgba(128, 128, 128, 0.3)`, selection `rgba(0, 122, 255, 0.18)`, error `#c62828`), so a host that does not define `--desktop-*` still shows the dividers, the selected row and the error colour; a value the Desktop defines wins.
- **view-layout**: The view MUST be a three-column grid of 200px, 320px and the remaining width, 100% tall, in 13px type, each pane scrolling vertically on its own.
- **public-surface**: The package index MUST export `MailBrowserModel`, `INITIAL_MAIL_BROWSER_STATE`, `MAIL_BROWSER_PAGE_SIZE`, `MailBrowserView` and the five types named in the Overview.
- **message-load-failure-display**: The model MUST track the chosen message with `messageStatus` ("idle", "loading", "loaded", "missing", "failed") and `messageError`, and the reader MUST leave "Loading…" when the load ends: a null answer shows the not-found notice and a failure shows its reason as an alert (see `message-status`, `view-reader-missing`, `view-reader-failed`).
- **unmount-cancel**: `MailBrowserView` MUST call `model.cancel()` when it unmounts (and when given a different model), so a load in flight no longer changes the model and leaves `loading` set for the next view on it.

## Appearance

The view styles itself with inline `CSSProperties`; it has no stylesheet. Sizes are CSS pixels.

- **Corner radius**: 6px on each row button.
- **Padding**: account pane 8px; account row 6px × 8px; message row 8px × 10px; reader pane 16px; error and loading text 8px.
- **Font**: inherited family; 13px base size; reader subject 18px; sender 600 weight; row buttons use `font: inherit`.
- **Background**: transparent, except the selected row, which uses `var(--desktop-selection, rgba(0, 122, 255, 0.18))`.
- **Foreground/Text**: inherited colour (row buttons use `color: inherit`); the error uses `var(--desktop-error, #c62828)`; empty-state text, loading text, snippet and reader meta lines use reduced opacity of 0.7, 0.7, 0.7 and 0.8, and the reader prompt uses 0.6.
- **Border**: 1px solid `var(--desktop-separator, rgba(128, 128, 128, 0.3))` on the right of the account pane and of the message pane. Row buttons have no border.
- **Shadow**: none.
- **Min/Max size**: root grid columns 200px, 320px and 1fr; height 100%; each pane has `minHeight: 0` and `overflowY: auto`. The snippet is one line, clipped with an ellipsis.

No font stack is set, so the page's own font applies. Spacing and text sizes here are the source's own values; the HIG and WCAG have no prescribed value for them (see the Windows guidance in Platform Notes for Fluent 2 equivalents).

## States

| State | Appearance change |
|-------|------------------|
| Default | Three panes: accounts, messages, reader. |
| Loading (list empty) | "Loading…" in the Messages region until the first messages arrive. |
| Loading (list present) | No indicator: a reload keeps the old messages on screen. |
| No accounts | "No mail accounts are connected. Connect Gmail on the hub to read it here." in the account pane, shown only when not loading. |
| Selected row | Account or message button gets the `--desktop-selection` background and `aria-current="true"`. |
| Message loading | Reader shows "Loading…" only while `messageStatus` is "loading". |
| Message missing | Reader shows "This message no longer exists." |
| Message failed | Reader shows `messageError` with `role="alert"`. |
| No message selected | Reader shows "Select a message to read it." |
| Error | Error text in the Messages region with `role="alert"`, in the `--desktop-error` colour. |
| Pressed | Not applicable: rows are native buttons and the source styles no pressed state. |
| Disabled | Not applicable: the source never disables a control. |
| Focused | Not applicable: the source styles no focus state, so the browser default ring applies. |

## Accessibility

- **Roles**: the account pane is a `nav` labelled "Mail accounts", the message list a `section` labelled "Messages", the reader an `article` labelled "Message". Each list is a `ul` with `role="list"` and each row is a `button` of `type="button"`; the reader subject is an `h2`.
- **Selection**: the selected account and message are marked with `aria-current="true"` (selection is conveyed by the attribute as well as the background).
- **Keyboard**: every account and message row is a native button, so Tab, Enter and Space operate it; the source adds no custom key handling.
- **Errors**: `state.error`, and a failed message's `messageError` in the reader, are rendered with `role="alert"`, so assistive technology announces them.
- **Loading**: the "Loading…" texts are plain paragraphs with no live region.
- **Click target**: rows are full-width buttons with at least 6px vertical padding on 13px text; the source does not set a 24px or 44px minimum.
- **Contrast**: NEEDS REVIEW: Not implemented in source. Secondary text (snippet, empty-state and reader meta lines) is set by opacity 0.6 to 0.8 over inherited colour, and the selected-row and error colours come from host-supplied `--desktop-*` variables, with fallbacks of rgba(128, 128, 128, 0.3) for separators, rgba(0, 122, 255, 0.18) for the selected row and #c62828 for errors when a host does not define them, so the source cannot say whether any of these meets WCAG 2.1 AA 4.5:1; a contrast measurement on the host's themes would settle it.

## Conformance Test Vectors

| ID | Requirements | Input | Expected |
|----|-------------|-------|----------|
| mail-ui-001 | reload-sequence, reload-default-account, reload-loading-flag, errors-in-state | Test "reloads: refresh, accounts, first account, its messages": fake client with accounts acct-1 and acct-2, two messages each; new model; call `reload()` | `refresh` called once; `selectedAccount` is "acct-1"; messages are "acct-1-m1" and "acct-1-m2"; `loading` false; `error` null |
| mail-ui-002 | select-account, select-message | Test "selects an account and a message": after `reload()`, `selectAccount("acct-2")`, then `selectMessage("acct-2-m2")` | `messages[0].id` is "acct-2-m1"; `message.bodyText` is "Body of acct-2-m2" |
| mail-ui-003 | reload-keeps-account | Test "keeps the selected account across reloads": reload, `selectAccount("acct-2")`, reload again | `selectedAccount` is "acct-2" |
| mail-ui-004 | sign-in-error | Test "asks for sign-in on 401 and reports other errors": `accounts()` rejects with an Error whose `status` is 401; call `reload()` | `error` is "Sign in again to read your mail."; `reload()` resolved without throwing |
| mail-ui-005 | error-message, list-failure-stops-loading | Same test: `accounts()` rejects with `Error("Server down")`; call `reload()` | `error` is "Server down"; `loading` false |
| mail-ui-006 | stale-list-ignored | Test "never lets a slow answer overwrite a newer one": `messages("acct-1")` waits on a gate; start `reload()`, then `selectAccount("acct-2")`, then release the gate and await the first `reload()` | `selectedAccount` is "acct-2"; messages are only "acct-2-only" |
| mail-ui-007 | subscribe-notify | Test "notifies subscribers": subscribe, `reload()`, unsubscribe | the listener was called more than zero times |
| mail-ui-008 | hub-mail-structural-fit, client-contract | Type test `hub-mail-fit.test.ts`: `expectTypeOf` of `HubMailClient` to `toMatchTypeOf` of `DesktopMailClient` | type check passes with no adapter |
| mail-ui-009 | view-no-accounts | Test "says no accounts are connected when accounts() is empty": render `MailBrowserView` with `accounts()` resolving to an empty list | text matching "No mail accounts are connected" is found |
| mail-ui-010 | view-account-rows, view-account-current, view-account-click | Test "lists accounts and marks the clicked one aria-current": accounts a1 "one@example.com" and a2 "two@example.com"; after load, click the "two@example.com" button | before the click the first button has `aria-current` "true"; after, the second has "true" and the first has no `aria-current` |
| mail-ui-011 | view-reader-prompt, view-message-rows | Test "shows the prompt before any message is chosen": a1 has one message "Lunch plans" | a button named "Lunch plans" appears and the text "Select a message to read it." is present |
| mail-ui-012 | view-message-click, view-reader-content | Test "shows subject, From, To and body after a message click": click the "Lunch plans" button; `message()` returns from "ann@example.com", to "bob@example.com", body "See you at noon." | heading "Lunch plans"; "From: ann@example.com"; "To: bob@example.com"; "See you at noon." |
| mail-ui-013 | view-error-alert, errors-in-state | Test "shows a role=alert error when messages() rejects": `messages()` rejects with `Error("mailbox unavailable")` | an element with role `alert` contains "mailbox unavailable" |
| mail-ui-014 | page-size | Source, `MAIL_BROWSER_PAGE_SIZE` and `#loadMessages`: call `reload()` with a client recording the `limit` argument | the client receives 200 |
| mail-ui-015 | initial-state | Source, `INITIAL_MAIL_BROWSER_STATE`: read it on a new model | `loading` false, `error` null, empty `accounts` and `messages`, other fields null; the object and its arrays are frozen |
| mail-ui-016 | select-account-same | Source, `selectAccount`: after `reload()` selects "acct-1", call `selectAccount("acct-1")` | no call to `messages()` is made and no state change occurs |
| mail-ui-017 | select-message-clear | Source, `selectMessage`: call `selectMessage(null)` | `selectedMessageId` and `message` are null and `message()` is not called |
| mail-ui-018 | cancel, stale-list-ignored | Source, `cancel`: start `reload()` with a gated `messages()`, call `cancel()`, release the gate | `loading` is false after `cancel()`; the released answer does not change `messages` |
| mail-ui-019 | message-selection-survives-list | Source, `#loadMessages`: select message "m1", then `reload()` returns a list without "m1" | `selectedMessageId` and `message` are null; with "m1" still listed both are kept |
| mail-ui-020 | error-message | Source, `describe`: `message()` rejects with a non-Error value | `error` is "Mail could not be loaded." |
| mail-ui-021 | reload-account-gone | Source, `reload`: accounts change to a list without the selected account | the first returned account is selected; an empty list gives `selectedAccount` null and no messages call |
| mail-ui-022 | view-message-fallbacks, view-reader-fallbacks | Source, `MailBrowserView`: message with null `from`, `subject` and `snippet` | the row shows "(unknown sender)" and "(no subject)" and an empty snippet; the open reader shows the same two fallbacks |
| mail-ui-023 | view-reader-to-omitted, view-reader-date, view-reader-body-fallback | Source, reader: message with `to` empty, `date` null and `bodyText` null, `snippet` "Noon?" | no "To:" line; no date line; the body shows "Noon?" |
| mail-ui-024 | view-list-loading, view-reader-loading | Source, view: `messages()` gated and an open message gated | "Loading…" shows in the Messages region while the list is empty, and in the reader while a message is selected and unloaded |
| mail-ui-025 | view-loads-on-show, view-landmarks, view-theme-variables, view-layout | Source, `MailBrowserView`: render with a model and read the DOM | `reload` ran once; the three landmarks have the labels "Mail accounts", "Messages", "Message"; the root grid has columns 200px 320px 1fr |
| mail-ui-026 | public-surface | Source, `index.ts`: import the package entry | the three values, the component and the five types are exported |
| mail-ui-027 | subscribe-notify | Source, `subscribe`: call the returned function, then `reload()` | the listener is not called |
| mail-ui-028 | stale-message-ignored | Source, `selectMessage`: gate `message()` for "m1", call `selectMessage("m1")`, then `selectMessage("m2")` and release the first answer; repeat with `selectAccount` or `cancel()` in place of the second call | `message` is never the answer for "m1"; after `selectAccount` or `cancel()` the released answer leaves `message` null |
| mail-ui-029 | reload-keeps-lists-while-loading | Source, `reload`: after a load with a selected message open, call `reload()` with `accounts()` gated and read the state | `loading` is true and `error` is null; `messages`, `selectedMessageId` and `message` still hold their earlier values |
| mail-ui-030 | view-message-current | Source, `MailBrowserView`: after load, click a message button | the clicked message button has `aria-current` "true" and the others have no `aria-current` |
| mail-ui-031 | sign-in-error | Source, `describe`: `accounts()` rejects with an Error whose `status` is 403; call `reload()` | `error` is "Sign in again to read your mail." |
| mail-ui-032 | view-error-alert | Source, `MailBrowserView`: render with a client that succeeds | no element with role `alert` is present in the Messages region |
| mail-ui-033 | select-account-retry, select-account-same | Test "retries a failed account when chosen again": `messages("acct-1")` rejects once, then succeeds; `reload()`, then `selectAccount("acct-1")` | `messages` is called a second time; `error` is null; the messages are shown. With no failure, choosing the selected account makes no call |
| mail-ui-034 | message-status, select-message, view-reader-loading | Test (model): gated `message()`; `selectMessage("m1")` then release | `messageStatus` is "loading" with `message` null, then "loaded" with the message |
| mail-ui-035 | message-status, view-reader-missing, message-load-failure-display | Test (model and view): `message()` resolves to null | `messageStatus` is "missing"; the reader shows "This message no longer exists." and no "Loading…" |
| mail-ui-036 | errors-in-state, error-message, view-reader-failed, message-load-failure-display | Test (model and view): `message()` rejects with an Error | `messageStatus` is "failed" and `messageError` is its message; `state.error` stays null; the reader shows it with role `alert` |
| mail-ui-037 | cancel, unmount-cancel, view-loads-on-show | Test "cancels loads in flight when the view unmounts": render with a gated load, unmount, release the gate | the model's state is unchanged by the released answer and `loading` is false; a message load interrupted by `cancel()` leaves `messageStatus` "idle" |
| mail-ui-038 | view-theme-fallbacks | Test "gives every --desktop-* colour a fallback": render with a failing list and read the inline styles | the separator, selection and error `var()` uses each match `var(--desktop-NAME, <fallback>)` |

No requirement is written with SHOULD, so no SHOULD vector is omitted. The two earlier open questions (`message-load-failure-display` and `unmount-cancel`) are settled and have vectors above.
## Edge Cases

- **Empty accounts** (MUST): `accounts()` resolves to `[]`, so `reload` sets `selectedAccount` to null, `messages` to `[]` and `loading` to false, without calling `messages()`; the view shows the no-accounts text.
- **Empty message list** (MUST): an account with no messages shows an empty list and no error; once loading ends no "Loading…" text appears.
- **Selected message leaves the list** (MUST): a refreshed list without the selected id clears the selection and the reader goes back to the prompt.
- **Null fields** (MUST): `from`, `subject`, `snippet`, `date` and `bodyText` may be null; the view uses the fallbacks above and the reader falls back from `bodyText` to `snippet` to an empty string.
- **Unauthorized** (MUST): a failure with `status` 401 or 403 shows "Sign in again to read your mail."; the model does not retry, refresh a token or sign the customer out.
- **Failed refresh** (MUST): `refresh()` failing fails the whole `reload`, since accounts are read after it inside the same guarded block; accounts and messages from before stay in state.
- **Message failure** (MUST): `message()` rejecting sets `messageStatus` "failed" and `messageError`, leaves `state.error` and the account's list as is, and the reader shows the reason as an alert; a null answer sets "missing" and the reader says "This message no longer exists."
- **Concurrent loads** (MUST): list loads and message loads are each superseded by a newer one using a counter, and a message load is also invalidated by `selectAccount` and `cancel`; a `reload` does not invalidate a message load in flight.
- **Boundary values** (MUST): the page is fixed at 200 messages; no paging or "load more" exists, so an account with more than 200 messages shows only the first 200 the client returns.
- **Re-entrancy** (MUST): `selectAccount` with the current account returns at once without touching state.
- **Listener changes during notify** (MUST): `#set` iterates over a copy of the listeners, so a listener that unsubscribes while being notified does not skip another listener.
- **Offline or disconnected** (MUST): a network failure surfaces as the client's rejection, so it reaches `state.error` like any other failure; the package has no offline cache and no reconnect or retry logic.
- **Unmount in flight** (MUST): the view calls `model.cancel()` on unmount, so a load in flight no longer lands in the model.
- **Retry a failed account** (MUST): choosing the failed account again reloads its messages.

## Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `model` (view prop) | `MailBrowserModel` | required | The model the view reads and drives. |
| `client` (model constructor) | `DesktopMailClient` | required | The source of accounts and messages. |
| `MAIL_BROWSER_PAGE_SIZE` | number | 200 | The `limit` passed to `messages()`; a constant, not an option. |

## Deep Linking

Not applicable: the package has no routes or URLs; the host decides where a `MailBrowserView` appears, and selection is held only in the model.

## Localization

Not applicable as a mechanism: the strings are fixed English text in source and the dates use `toLocaleString`, which follows the browser locale. The strings are:

| String Key | Default (en) | Context |
|-----------|-------------|---------|
| (none) | No mail accounts are connected. Connect Gmail on the hub to read it here. | Empty account pane |
| (none) | Loading… | Empty message list while loading; reader while a message loads |
| (none) | (unknown sender) | Null sender in a row or the reader |
| (none) | (no subject) | Null subject in a row or the reader |
| (none) | Select a message to read it. | Reader with no message selected |
| (none) | Sign in again to read your mail. | 401 or 403 failure |
| (none) | Mail could not be loaded. | Failure that is not an `Error` |
| (none) | Mail accounts, Messages, Message | Landmark labels |

## Accessibility Options

| Option | Behavior |
|--------|----------|
| Reduce Motion | Not applicable: the view has no animation or transition. |
| Increase Contrast | Not applicable: the source reads no contrast preference; colours come from the host's `--desktop-*` variables. |
| Differentiate Without Color | Selection is conveyed by `aria-current="true"` as well as the background colour; the error is conveyed by text with `role="alert"`. |

## Feature Flags

Not applicable: the source reads no flags.

## Analytics

Not applicable: the source emits no events.

## Privacy

- **Data collected**: none by this package; it displays the sender, recipients, subject, snippet, date and body of the customer's mail, and account emails.
- **Storage**: the model holds mail only in memory for the life of the model; nothing is written to storage or cookies.
- **Transmission**: the package makes no network calls itself; the injected `DesktopMailClient` does.
- **Retention**: until the model is discarded or the lists are replaced; `cancel()` does not clear what is already held.

## Logging

Not applicable: the source writes no logs; errors go to `state.error` and are not logged.

## Platform Notes

- **SwiftUI**: Not applicable: Apple apps use the Swift `MailBrowserModel` ([adhintegrations.ingredient.integrations.mail.mail-browser-model](cookbook:b3edb32d-7473-464b-acfb-c19cdd44e99e)), an `ObservableObject` that reads a `MailClient`. It differs from this model: it has mailboxes (labels) per account, a paged list with `hasMore`, marks a message read when it is opened, and reads provider status first; this model has accounts only, a fixed page of 200 and no mark-read. Both route all actions through one tested object and report failures in a message instead of throwing.
- **Compose**: Not applicable: this package is not used on Android. A port would use a `ViewModel` exposing a `StateFlow` of the state, with `Job`s cancelled by a new load in place of generation counters (`collectLatest` or `flatMapLatest` do the superseding), and a three-pane `Row` (or a list-detail pane scaffold) with `LazyColumn` lists and `selected` set on list items.
- **React/Web**: the source platform. `mail-browser-model.ts` is framework-free: private fields, a `Set` of listeners and two generation counters (`#listGeneration`, `#messageGeneration`); state is replaced rather than mutated, which is what `useSyncExternalStore` needs, and the same snapshot function serves the server render. `mail-browser-view.tsx` styles everything inline with `CSSProperties`, reads the host's `--desktop-separator`, `--desktop-error` and `--desktop-selection` variables, and uses native buttons so keyboard support comes free. `index.ts` is the entry; the package builds with `tsup` and ships `dist/`. Follow WCAG 2.1 AA for contrast and focus visibility on the host's themes ([WCAG 2.1](https://www.w3.org/TR/WCAG21/)).
- **AppKit / UIKit**: Not applicable: Apple apps use the Swift recipe's view controllers. A native port starts from an `NSSplitViewController` of three panes (a source-list `NSTableView`, a message `NSTableView`, a reader) on macOS, or a `UISplitViewController` in triple-column style on iOS; the model replaces the generation counters with cancelling the `Task` of the previous load.
- **WinUI 3**: Build the three panes as a `Grid` with three `ColumnDefinition`s of 200, 320 and `*` effective pixels, separated by 1px `Border`s whose brush is `DividerStrokeColorDefaultBrush`, or use `NavigationView` for the accounts and a `ListView` plus a reader pane for the rest. Use a `ListView` with `SelectionMode="Single"` for accounts and for messages (its built-in selected, pointer-over and pressed visual states replace the `--desktop-selection` background and the `aria-current` attribute, and `AutomationProperties.Name` carries the email or the "sender, subject" text), and put each row in a `DataTemplate` of three `TextBlock`s (sender in `FontWeight="SemiBold"`, subject, snippet with `TextTrimming="CharacterEllipsis"` and `MaxLines="1"`). Show the reader in a `ScrollViewer` with a `TextBlock` heading (`SubtitleTextBlockStyle`) and a selectable body `TextBlock` with `TextWrapping="Wrap"` and `IsTextSelectionEnabled="True"`. Show the error in an `InfoBar` with `Severity="Error"` and `IsOpen` bound to the state's error, which announces through UI Automation as `role="alert"` does on the web, and the loading text as a `ProgressRing` or text with `AutomationProperties.LiveSetting="Polite"`. Implement the model as a class that raises `INotifyPropertyChanged` (or an `ObservableObject` from CommunityToolkit.Mvvm) with a `CancellationTokenSource` per load in place of the generation counters, and take every colour from Fluent 2 theme resources (`SubtleFillColorSecondaryBrush` for the selection, `SystemFillColorCriticalBrush` for the error) so light, dark and high-contrast themes work ([Fluent 2](https://fluent2.microsoft.design/)). Keyboard: `ListView` gives arrow-key navigation, which differs from the web's Tab-per-row buttons, and its 40px default item height meets the Fluent touch guidance the web rows do not state.

## Reference Implementations

| Platform | Location | Conformance |
|----------|----------|-------------|
| web | `packages/web/packages/mail-ui/src/` | confirmed (1.0.1) |

## Design Decisions

**Decision**: Both parts live in one package with one recipe, and the model has no framework dependency.
**Rationale**: The model is the tested unit and the view only reads it and calls its actions, as in the Swift recipe; a host can drive the model with another view or none. `useSyncExternalStore` with `subscribe` and `state` is all the binding needs.
**Approved**: pending

**Decision**: `DesktopMailClient` is a structural interface that `HubMailClient` satisfies, not an import of it.
**Rationale**: The source comment says the Desktop "takes no dependency on it; any other mail source can stand in". A type test (`hub-mail-fit.test.ts`) catches drift between the two.
**Approved**: pending

**Decision**: Every load carries a generation, and a result is dropped when a newer load of the same kind has started; `selectAccount` and `cancel` also invalidate message loads.
**Rationale**: A slow answer must never overwrite a newer one. The test "never lets a slow answer overwrite a newer one" is the contract, and a counter needs no support for aborting the client's request.
**Approved**: pending

**Decision**: Errors are written to `state.error` and never thrown, and a 401 or 403 becomes the fixed text "Sign in again to read your mail."
**Rationale**: The view renders a plain alert, and a signed-out customer needs an instruction, not an HTTP error. The model holds no sign-in logic.
**Approved**: pending

**Decision**: A reload keeps the old lists on screen while it runs and the page size is a fixed 200.
**Rationale**: The source clears the lists only in `selectAccount` and when the refreshed list lacks the selection; a reload that blanked the panes would flicker. Paging and a "load more" control are not in the source.
**Approved**: pending

## Compliance

| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | Best Practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | Best Practices |

The model, the view and the client interface are separate, and the model and view share no logic beyond the state type. `mail-browser-model.test.ts` (6 tests), `mail-browser-view.test.tsx` (5 tests) and `hub-mail-fit.test.ts` (one type test) cover the main paths; the status is partial because `cancel`, `selectAccount` on the current account, `selectMessage(null)`, selection survival across a reload, the 403 path, a non-Error failure and the reader's fallbacks (null subject, sender, date and body, and an empty recipient list) have no test.

## Change History

| Version | Date | Author | Summary |
|---------|------|--------|---------|
| 1.0.2 | 2027-01-01 | Mike Fullerton | Compliance cites guideline rules in place of the retired compliance checks |
| 1.0.1 | 2026-12-03 | Mike Fullerton | Settled the load-failure and unmount requirements after review fixes |
| 1.0.0 | 2026-12-03 | Mike Fullerton | Initial creation from @adh-integrations/mail-ui |
