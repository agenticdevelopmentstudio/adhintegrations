---
title: "Integrations Pane"
type: ingredient
version: 1.0.1
status: review
language: en
created: 2026-12-03
modified: 2027-01-01
author: mfullerton
copyright: 2026 mfullerton
license: MIT
summary: "The web Integrations surface: a destinations rail and an integrations master/detail pane over hub-api, with add/connect dialogs, bulk verbs, JSON portability, the OAuth/GitHub App callback and its sessionStorage hand-off."
platforms:
  - typescript
  - web
tags:
  - integrations
  - pane
  - oauth
  - web
depends-on: []
related:
  - 45c318d7-dd3e-491c-8811-eb2a3d79bca9
  - eb43aec5-c57d-48c2-acc5-f3ebae99aec1/201572ee-2e0f-4839-94f5-252f8044c4bf
  - eb43aec5-c57d-48c2-acc5-f3ebae99aec1/4af83bb1-0178-462a-b0fc-ae009b63133f
references:
  - packages/web/packages/pane/package.json
  - packages/web/packages/pane/sources.css
  - packages/web/packages/pane/src/index.ts
  - packages/web/packages/pane/src/IntegrationsPane.tsx
  - packages/web/packages/pane/src/IntegrationsFeature.tsx
  - packages/web/packages/pane/src/IntegrationDetail.tsx
  - packages/web/packages/pane/src/IntegrationDetailView.tsx
  - packages/web/packages/pane/src/IntegrationData.tsx
  - packages/web/packages/pane/src/AddIntegrationModal.tsx
  - packages/web/packages/pane/src/ConnectAccountDialog.tsx
  - packages/web/packages/pane/src/ConnectionDataView.tsx
  - packages/web/packages/pane/src/AudienceSyncSettings.tsx
  - packages/web/packages/pane/src/ProviderConnections.tsx
  - packages/web/packages/pane/src/PlaidLinkLauncher.tsx
  - packages/web/packages/pane/src/IntegrationsOAuthCallback.tsx
  - packages/web/packages/pane/src/oauth-callback-store.ts
  - packages/web/packages/pane/src/integration-draft-store.ts
  - packages/web/packages/pane/src/integrationBulkActions.ts
  - packages/web/packages/pane/src/integrationPortability.ts
  - packages/web/packages/pane/src/destinations.ts
  - packages/web/packages/pane/src/first-read.ts
  - packages/web/packages/pane/src/parse-path.ts
approved-by: ""
approved-date: ""
id: fe75c37d-af15-4409-8a51-fb9a8d87d88d
---

# Integrations Pane

## Overview

`@adh-integrations/pane` is the web UI for managing integrations in a console. It is a set of React components, a few framework-free modules and one stylesheet; it has no server of its own and reads and writes only through the client in [integrations](cookbook:45c318d7-dd3e-491c-8811-eb2a3d79bca9) (`integrationsApi`) and the adhsdk data, auth, crud, resource and ui packages.

There are two entry components. `IntegrationsFeature` is the full surface for a workspace: a "Destinations" rail (the workspace itself, its personas and its products) and, for the chosen destination, an `IntegrationsPane`. `IntegrationsPane` manages the integration configs of one ecosystem as a master/detail level: the list, add, remove, select, export, import, test and transfer verbs, and a detail editor for the open row. Around those sit the add-integration picker and the per-provider configure dialog, the connect-account dialog and the connected-accounts manager, synced-data views, Plaid Link, the OAuth and GitHub App callback page, and local drafts of unfinished integrations.

Pieces that do not need a browser are separate so a server component or a test can use them: the URL grammar (`./parse`), the export format, the OAuth hand-off store and the first-read loaders. The package exposes four entries: `.`, `./sources.css`, `./oauth-callback` (the callback component) and `./parse`. The barrel is a client module, so a server component imports the grammar from `./parse` and never from the barrel.

The source is hard-coded English, has no analytics, flags or logging of its own, and stores secrets nowhere in the browser.

## Behavioral Requirements

### List, filter, selection and bulk verbs (IntegrationsPane)

- **pane-two-reads**: The pane MUST read two lists with `useResourceList`: the ecosystem's configs under the key `ecosystem:<ecosystemId>:integrations` (via `loadIntegrationConfigs`) and the provider catalog under `integrations:providers`. It MUST treat the rows as not loaded until both lists have loaded.
- **pane-stable-empty**: A failed read MUST become a module-level constant empty list (not a fresh array), so the memo that builds the rows keeps its identity between renders.
- **pane-address**: A row's address MUST be `addressOf(row)`, which is the row's `rdid` when it has one and its `id` otherwise. The pane MUST use that address for selection, React keys, the leaf's `onSelect` and the master/detail form's `getId`.
- **pane-merge-fetched**: `mergeFetchedRow(configs, fetched)` MUST return the configs unchanged when `fetched` is null. Otherwise it MUST add `fetched` only when no config has the same `addressOf`, and MUST sort the result by `name.localeCompare`. It MUST NOT compare raw `rdid` values, because two unmapped rows both have `rdid` null and would read as the same row.
- **pane-deep-link-fetch**: When the selection (from the URL leaf or the master/detail form) names a config that is not in the list, the pane MUST fetch it by id with `integrationsApi.getProviderConfigById` through `useResourceItemQuery` and merge it in with `mergeFetchedRow`.
- **pane-provider-filter**: When `providerIds` is given, the pane MUST show only configs of those providers, offer only those providers in the add picker, and apply the same test to a deep-linked or fetched config. An empty array MUST show nothing. An omitted `providerIds` MUST show the whole catalog. The filter MUST be keyed by `JSON.stringify` of the array, so a new array with the same contents does not reset anything.
- **pane-row-icon**: A row's icon MUST come from its provider's first service type: email, sms, messaging, messages, calendar, tasks, bookmarks, notes, music, social, profile, financial and billing each have an icon, and any other value (or no provider) uses a plug.
- **pane-level**: The list MUST be a master/detail level with the id `integrations-list`, the provider subtitle as the row sublabel, the rail's `+` hidden, and a gear button in the title row labelled "Add integration" (`aria-haspopup="dialog"`) that opens the add picker. Its empty labels are "Couldn't load integrations.", "Loading…" and "No integrations yet.".
- **pane-bar**: The pane MUST publish a button bar labelled "Integration actions" through a toolbar portal, with, in order: Add, Remove, Select, Export, Import, Test, Transfer, a spacer, Save, and the detail header actions (help and the API button). Transfer MUST be present only when `workspaceSlug` is given. Save MUST be present only when a row is open.
- **pane-select-mode**: The Select button MUST switch the list into batch-select mode with tick boxes (the button then reads Done). Batch selection MUST reset when `${ecosystemId}|${providerFilterKey}` changes.
- **pane-targets**: The targets of Remove, Export, Test and Transfer MUST be the ticked rows in select mode and otherwise the open row. With nothing to act on the verbs MUST be disabled.
- **pane-remove**: Remove MUST ask for confirmation in an alert modal titled "Confirm deletion", with copy that names the one row when one is targeted and counts them when several are, and Delete and Cancel buttons. After the answer it MUST delete each row with `deleteProviderConfigById`, re-read the list, and clear or untick only the rows that actually left (matched by id or rdid).
- **pane-bulk-test**: Bulk Test MUST call `testProviderConfig` for each target whose provider is `testable`, mark the others skipped, and report each row. It MUST be disabled with a reason: "Select an integration to test.", "This provider has no test." or "None of the selected integrations has a test.". With an editor row open and nothing ticked, Test MUST be the editor's own test.
- **pane-bulk-isolation**: Every bulk verb MUST settle per row; one row's failure MUST NOT cancel or hide the others' results. Each row's failure MUST read the thrown error's own message (`errMsg`) and fall back to a verb-specific line only when the error carries none: "That integration could not be reached." for a test row, "<name>: couldn't be removed." for Remove, "couldn't be created." for an import entry and "<name>: couldn't be transferred." for Transfer. Transfer failures MUST be joined into one error, each as "<name>: <message>". A failed re-read of the list after a verb MUST be appended to the existing error as the error's message or "The list couldn't be re-read.".
- **pane-bulk-export**: Export MUST build a document from the target rows and save it through `saveTextFile` (description "Integrations export"), named by `exportFilename`. A failure MUST show the error's message, or "That export couldn't be saved." when it has none.
- **pane-bulk-import**: Import MUST read a file through `readTextFile`, parse it with `parseExport`, split it with `splitImport`, create each new entry with `createProviderConfig`, and report what was created, skipped as already here, skipped for an unknown provider, failed, and which created entries need credentials entered. A failure MUST show the error's message, or "That file couldn't be imported." when it has none. The report line MUST read "Imported <names>." (the created names joined with ", ") or "Nothing new was imported." when none was created. The hidden file input (accept JSON, visually hidden) MUST clear its value on each change so the same file can be chosen twice.
- **pane-bulk-transfer**: Transfer MUST open a dialog with a labelled target select (`int-transfer-target`) and Cancel and Transfer ("Transferring…") buttons, and MUST call `transferProviderConfig(ecosystemId, row.id, {targetEcosystemId})` per row. The result MUST read "Transferred N integration(s)", followed by ", with M connected account(s)." when M is above zero and "." otherwise. Transfer MUST be disabled with the transfer-targets error, "Still reading where these could go." or "There is nowhere else in this workspace to move these to.".
- **pane-reports**: Results MUST render inline in the pane: a test-rows list, an import report with the sections "Already here, skipped", "No such provider in this console", "Couldn't be created" and "Open these and enter their credentials", the line "Imported <names>." or "Nothing new was imported.", and a Dismiss button. Errors for load, catalog and transfer MUST render with `ErrorText`.
- **pane-on-changed**: `onChanged` MUST fire after a successful create, save, rotate, remove, import (when any entry was created), transfer and adopt, and MUST NOT fire on a failure.
- **pane-no-row**: With no row open the pane MUST show "Loading…" while loading, the load error with a "Try again" ("Trying…") button, or a hint to select an integration to configure or add one.

### Detail editor (IntegrationDetail, IntegrationDetailView)

- **detail-input**: The editor's draft (`IntegrationInput`) MUST hold providerId, name, clientId, clientSecret, scopes (text), authUrl, tokenUrl, userinfoUrl, validateUrl, credentialStyle ("", form_body or basic_auth), endpoints, fields and enabled. `intBlank` MUST start with enabled true.
- **detail-secret-write-only**: `clientSecret` MUST be write-only: `intToInput` MUST always set it to the empty string, and a blank secret MUST be omitted from the request body. A configFields secret field MUST be sent only when it is not blank.
- **detail-config-fields**: A provider that declares `configFields` (not only api_key providers) MUST edit through those fields, and this MUST take precedence over its auth method. `intToInput` copies the string entries of the stored `config` (except `enabled`) into `fields`; `enabled` is true unless the stored value is `false`.
- **detail-methods**: Owner-configurable auth methods are oauth, oauth_instance, plaid_link, api_key and github_app. Other methods MUST show a note that the integration is not configurable here and MUST NOT be validated.
- **detail-labels**: `authMethodLabel` MUST read OAuth, "OAuth (self-hosted instance)", "Plaid Link", "API key", "App password", "GitHub App", and Unknown for anything else.
- **detail-credential-shape**: github_app MUST be edited as "App ID" and "Private key" (a multi-line field, no scopes, no advanced section). Every other method MUST use "Client ID" and "Client secret" with scopes and an Advanced disclosure holding the Authorization, Token, Userinfo and Validate URLs and a Credential style select.
- **detail-validate**: `intValidate` MUST, for configFields providers, return "<label> is required." for the first empty required field, skipping a secret field whose config already has a stored secret. For others it MUST return "<idLabel> is required." when the identifier is empty.
- **detail-scopes**: `parseScopes` MUST split on whitespace and commas, and `intToInput` MUST join scopes with a space.
- **detail-differs**: `intDiffers` MUST ignore the name by default (the exit guard must not fire on a name-only edit) and include it when asked. It MUST compare trimmed values, parsed scopes, and the JSON of endpoints and fields.
- **detail-submit-gate**: `useIntegrationSubmit` MUST block with "A name is required." first and otherwise with `intValidate`. In saved mode `dirty` MUST compare to a baseline captured once per mount and re-set after a save, using the name-inclusive comparison; in add mode it is always dirty. `canSubmit` MUST be dirty and not blocked, and `run` MUST re-check it and the busy flag.
- **detail-submit-quiet**: The blocked reason MUST show only after the user has touched the form (in add mode: differs from blank; in saved mode: dirty), so a blank add form and an untouched invalid saved row stay silent.
- **detail-submit-calls**: Add MUST call `createProviderConfig` and then clear the form and call `onSaved(row)`. Saved mode MUST call `updateProviderConfig(ecosystemId, config.id, {name: trimmed, ...body})`, re-baseline, and call `onSaved`. A failure MUST show the error's own message and fall back to "Couldn't add the integration." (add) or "Couldn't save the integration." (saved). Button labels are "Add Integration"/"Adding…" and "Save"/"Saving…".
- **detail-github-app-prefetch**: After saving or adding a github_app integration the editor MUST call `integrationsApi.adoptInstallations(providerId, {ecosystemId, providerConfigId})` without waiting for it in the save, swallow its error, and call `onAdopted` when it ends. Other methods MUST NOT.
- **detail-test**: `useIntegrationTest` MUST call `testProviderConfig` for a stored config and `testProviderCredentials(providerId, {ecosystemId, ...})` for a draft. A test MUST be available only for a `testable` provider that is saved or being added. It MUST be blocked with "Save your changes before testing them." when a stored config is dirty and "Enter a credential to test." when adding with no credential. A request that could not be made MUST show the error's message, or "<displayName> could not be reached with these credentials." when it has none. `onAdopted` MUST fire when the answer adopted anything.
- **detail-test-report**: The test report MUST render in a `role="status"` region, with the summary in green when the result is ok and red otherwise.
- **detail-cards**: The detail body MUST show a provider-info card (links open in a new tab with `rel="noopener noreferrer"`), a Configuration card (the `int-name` field, the method's fields, Save and Test, errors, the report, and the blocked reason as `role="status"`), a Deliverability webhook card when the config carries that field, a "What this does" card, connected accounts, and synced data. `hideSubmit`, `hideTest` and `hideProviderInfo` MUST let a host take over those parts.
- **detail-connections-methods**: The connected-accounts section MUST show only in saved mode for oauth, oauth_instance, plaid_link and app_password. A github_app MUST show no connected-accounts section and no Connect-account control.
- **detail-webhook**: The card is titled "Deliverability webhook". With no public base URL (a null webhook) it MUST say so in red ("no public base URL configured", naming `AUDIENCE_PUBLIC_BASE_URL`, and that bounced and complained addresses are never suppressed and will be mailed again), show no URL and offer no rotate action. Otherwise it MUST show the backend's instruction for the provider's own setting, the URL with a "Copy webhook URL" button, and the name of the secret header (`secretHeader`) the secret travels in. With a stored secret it MUST show it with a "Copy webhook secret" button and offer "Generate a new secret" (destructive styling). It MUST warn in red ("No secret is stored for this integration…") when none is stored, show no secret copy button, and offer "Generate a secret". The button reads "Generating…" while busy. The rotate action MUST confirm with `window.confirm` (different copy with and without a secret), call `rotateWebhookSecret`, then `onRotated(row)`, and on failure show the error's message, or "Couldn't generate a new webhook secret.", in the shared error text (an alert). It MUST NOT start a second rotation while one is running. A successful rotation MUST NOT reset the draft.
- **detail-saved-callbacks**: In the pane, `onSaved` MUST refresh the list, reset the draft from the saved row, and fire `onChanged`. `onRotated` MUST refresh and fire `onChanged` without resetting the draft.

### Add and connect (AddIntegrationModal, ConnectAccountDialog, PlaidLinkLauncher, ProviderConnections)

- **add-picker**: The picker MUST be a dialog "Add integration" ("Pick a service to configure for this ecosystem.") of fixed height, with a filter input that is a combobox (`aria-activedescendant`) over a "Services" listbox of `role="option"` rows sorted by display name. The filter MUST match display name, subtitle and description, ignoring case. The first visible row MUST be highlighted and re-derived when the filter changes.
- **add-picker-keys**: ArrowDown, ArrowUp, Home and End MUST move the highlight without leaving the filter box; Enter, the footer OK (disabled with no highlight) and a double-click MUST open the highlighted service; Escape MUST be left to the dialog. Empty states are "Loading…" while providers are null and "No services match.".
- **add-reset**: The picker's state MUST reset when it opens or its ecosystem changes.
- **add-configure**: Opening a service MUST show `ConfigureProviderDialog`: a form titled with the display name whose Enter submits (OK reads "Add Integration"/"Adding…"), a Test button in the body, and no repeated provider card. Cancel MUST return to the picker and add nothing. After a save it MUST clear the draft, close both dialogs and call `onAdded(row)`; the pane then refreshes, fires `onChanged` and selects the row.
- **add-drafts**: The configure form MUST save a draft on every change with `saveDraft`, and the picker MUST show "You have an unfinished integration." with Resume and Discard when a draft exists for the ecosystem, using the first drafted provider.
- **draft-store**: Drafts MUST live in localStorage under `adh.int-draft.<ecosystemId>.<providerId>` as `{v: 1, providerId, draft}`. `saveDraft` MUST blank `clientSecret` and every secret field value. Every function MUST be safe with no `window` and MUST NOT throw on malformed storage. `loadDraft` MUST return null for a missing or invalid entry and otherwise merge onto `intBlank(providerId)`, forcing the providerId to the key, a blank secret and string-only maps. `listDrafts` MUST skip malformed entries.
- **connect-dialog**: `ConnectAccountDialog` titled "Connect <displayName>" MUST branch on `authMethod`: api_key (the provider's configFields, then `connect`), app_password (`connect` naming the saved config, nothing entered), oauth (`getAuthUrl`, stash, redirect), oauth_instance (`registerInstance` from the saved config's instance URL, stash, redirect to `authorizeUrl`) and plaid_link (`createLinkToken`, Plaid Link, then `connect` with the public token). Any other method MUST read "This provider can't be connected here.".
- **connect-needs-config**: For app_password, oauth, oauth_instance and plaid_link the dialog MUST say to save the client configuration first and offer no action until a saved config exists. oauth_instance MUST also keep Continue disabled, with its own message, when the config has no instance URL.
- **connect-redirect**: For oauth and oauth_instance the dialog MUST stash the pending connect under the signed `state` (with the redirect URI from `oauthCallbackUrl()` and the return address from `currentReturnTo()`) before it calls `window.location.assign`, and MUST leave `busy` set because the page is leaving.
- **connect-direct**: api_key, app_password and Plaid connects MUST finish in place by calling `onConnected` and closing.
- **connect-guard**: The dialog MUST NOT close mid-request, MUST reset error, fields and the Plaid token whenever it opens, and MUST NOT set state after unmount. A failure MUST be reported with `reportUnexpectedAuthError` (feature `integration-connect`, step the auth method) and shown with a method-specific fallback message.
- **connect-github-app-absent**: The dialog MUST NOT handle github_app. A GitHub App connects at save time and from the Test button.
- **plaid-launcher**: `PlaidLinkLauncher` MUST open Plaid Link as soon as it is ready, report success with the public token, and report an exit with the `display_message`, else the `error_message`, else null. A script load failure MUST be reported as an exit with the error's message. It MUST render a `role="status"` line, "Plaid Link is open — finish connecting there." or "Loading Plaid Link…". An exit MUST drop the single-use link token so a retry mints a new one.
- **connections-manager**: `ProviderConnections` ("Connected accounts", with a "Connect account" action in its header) MUST read the ecosystem's connections under `ecosystem:<ecosystemId>:integration-connections` (without the list's own error reporting), keep those whose `provider` is this provider, and show "Loading…" until the read settles and "No account connected." when none remain. A failed read MUST be reported with `reportUnexpectedAuthError` (feature `integration-connections`, step `load`) and shown. Each connection MUST show its title (`displayName`, else `username`, else `externalAccountId`, else the provider's display name), the last-sync line ("Never synced" when there is no valid date, otherwise "Last synced <date>"), `lastError` in red when present, and a status badge (active success, pending blue, error error, revoked orange, any other neutral). Each MUST offer "Sync now" ("Syncing…" and disabled while running) and "Disconnect". For gmail, reddit, mailchimp and klaviyo each MUST also hold a "Sync settings" disclosure. Sync MUST clear the row's old note, show "Sync started." on success and re-read the list; a 503 (service unavailable) MUST show "Sync isn't available yet — no worker is running for this provider." without reporting it; any other failure MUST be reported (step `sync`) and show the error's message or "Sync failed.". Disconnect MUST confirm in an error-toned alert modal titled "Disconnect account" whose copy reads "Disconnect <name>? This removes the connection and tombstones the data it synced.", with Disconnect and Cancel; success MUST close it, re-read and call `onConnectionsChanged`; failure MUST be reported (step `disconnect`) and show the error's message or "Couldn't disconnect that account.". A connect through the dialog MUST re-read and call `onConnectionsChanged`.
- **connections-settings-dirty**: Each sync-settings form MUST be dirty when any field differs from its baseline (the text it opened with, re-set to the saved text after a successful save). Save ("Save sync settings", "Saving…") MUST be enabled only when dirty, not busy and not blocked. A blocked reason MUST show as a `role="status"` line only when there is no error and the form is dirty, so an already-invalid stored value stays silent until touched; pressing Enter and clicking Save MUST both re-check it and show it as the error. Every form MUST report its dirtiness to the exit guard through `useReportSettingsDirty` under `integration-sync-gmail-<connectionId>`, `integration-sync-reddit-<connectionId>` or `integration-sync-mailchimp-<connectionId>` (klaviyo shares the mailchimp key), so an invalid draft still counts as unsaved work, and the report is withdrawn when the disclosure collapses. A failed save MUST be reported with `reportUnexpectedAuthError` (feature `integration-connections`, step `gmail-settings`, `reddit-settings` or `mailchimp-audience-settings`) and show the error's message or "Couldn't save sync settings."; success shows "Sync settings saved." and any edit clears it.
- **connections-gmail-settings**: The gmail form MUST edit "Label ids" (comma-separated, prefilled from `syncSettings.gmailLabelIds`, placeholder `INBOX, IMPORTANT`, hint that blank keeps INBOX) and "History window (days)" (a number input from 1 to 366, prefilled from `syncSettings.gmailWindowDays`, hint that blank keeps the default). A window MUST be blank or a whole number from 1 to 366, else the blocked reason is "Window must be a whole number of days between 1 and 366.". Save MUST call `patchSettings(connectionId, {gmailLabelIds?, gmailWindowDays?})` with each key present only when it has a value: the trimmed non-empty label ids, and the window as a number. A blank field is therefore omitted, never sent as an empty value.
- **connections-reddit-settings**: The reddit form MUST edit "Watched subreddits" (comma-separated, a leading `r/` stripped from each, prefilled from `syncSettings.redditSubreddits`, hint that blank syncs only the inbox) and "Keyword filter" (comma-separated, prefilled from `syncSettings.redditKeywords`, hint that blank keeps everything). Each subreddit name MUST match `^[A-Za-z0-9_]{2,21}$`, else the blocked reason is `"<name>" is not a subreddit name (letters, digits, _; 2–21 chars).` naming the first bad entry. Save MUST call `patchSettings(connectionId, {redditSubreddits, redditKeywords})` with both arrays always present, so clearing a field sends an empty array.
- **audience-settings**: `AudienceSyncSettings` (mailchimp and klaviyo) MUST edit a comma-separated "Audience ids" field (placeholder `a1b2c3d4e5`, hint that empty syncs only the audience list) prefilled from `syncSettings.audienceIds`, and it has no validation of its own: Save is enabled whenever the text differs from the baseline. Save MUST send `patchSettings(connectionId, {audienceIds})` with the trimmed non-empty ids, an empty array included, which means roster only. It MUST show "Sync settings saved." on success and the error's message or "Couldn't save sync settings." on failure, after reporting with `reportUnexpectedAuthError`.

### OAuth callback (IntegrationsOAuthCallback, oauth-callback-store)

- **callback-store-keys**: A pending connect MUST be stashed in sessionStorage under `int-oauth-connect:<state>`, so two connects in flight do not clobber each other, and a spent one MUST leave a tombstone under `int-oauth-consumed:<state>`. `stashPendingConnect` MUST swallow storage errors.
- **callback-store-read**: `readPendingConnect(state)` MUST return null when the stash is missing, is not valid JSON, has an `authMethod` other than oauth, oauth_instance or github_app, has an empty or non-string providerId, serviceType, ecosystemId or returnTo, has a `returnTo` that fails `safeReturnTo`, or is an oauth or oauth_instance stash with an empty `redirectUri`. A same-origin absolute `returnTo` MUST be reduced to its path, query and hash. It MUST NOT require a `redirectUri` of github_app.
- **callback-store-present**: `hasPendingConnect` MUST be a plain check that a key exists, true even for a stash that cannot be read back (including one rejected only by its `returnTo`), and false once the entry is cleared or for a state never stashed here.
- **callback-store-tombstone**: `markPendingConnectConsumed(state, returnTo?)` MUST store the return address (or an empty string). `consumedReturnTo` MUST return null unless the stored value starts with "/" and passes `safeReturnTo`, so an old-build tombstone of "1" yields null. `clearPendingConnect` MUST remove only the stash, so the tombstone outlives it and a replay is recognizable.
- **callback-return-to**: `currentReturnTo()` MUST be `safeReturnTo` of the current address, keeping its query and hash, and `FALLBACK_RETURN_TO` (`/home#connections`) when that is not safe. `CONNECTIONS_HASH` is `#connections`. A protocol-relative path MUST be refused, and the result MUST always be origin-relative.
- **callback-ladder**: On mount the callback MUST decide in this order. An `error` query parameter ends in error with "Authorization was cancelled or failed (<error>)." A missing `state` ends in error ("missing its round-trip state"). A tombstone for the state shows done, "This connection is already set up — nothing left to finish.", with the tombstone's return address. A stash that is present but unreadable ends in error ("saved details are unreadable"). A missing context (no stash and no recovery) ends in error ("expired or was already used"). While the session is loading it MUST wait. A visitor who is not signed in gets an error that is not final ("Your session isn't active…"). A stale `state` (by `decodeOAuthStateClaims` and `isOAuthStateFresh`) ends in error ("has expired"). A `state` whose `customerId` is not the signed-in user gets an error that is not final ("started from a different account").
- **callback-retry**: An error that is not final MUST allow the effect to run again when the session changes, and a final one MUST NOT run again. Effects run twice under StrictMode; the connect MUST still happen once.
- **callback-connect**: After the ladder the callback MUST show "Finishing your connection…" and call `integrationsApi.connect` by method. github_app: `setup_action=request` MUST say an owner must approve; no `installation_id` MUST say the installation id is missing; otherwise connect with `{type: "github_app", providerId, serviceType, ecosystemId, installationId, state}`. oauth: a missing `code` is an error, otherwise connect with the code, the exact stashed redirect URI and the state. oauth_instance: connect with the code and the state and no redirect URI.
- **callback-success**: On success the callback MUST write the tombstone and call `router.replace(returnTo)` with the whole address the flow started from.
- **callback-spent**: A failed connect MUST clear the stash only when the backend answered with a status that consumes the credential: a status below 500 other than 408 and 429. No status, 408, 429 and any 5xx MUST keep the stash so the retry works. A 409 whose message contains `already connected to '<providerId>'` MUST be treated as success (tombstone, "already set up" message, no navigation). A 409 that names an installation MUST still be an error. Other failures MUST be reported with `reportUnexpectedAuthError` (feature `integration-oauth-callback`) and show the message or "Couldn't finish the connection.". A missing authorization code MUST keep the stash.
- **callback-recover**: When there is no usable stash (for example the return landed on another origin), the callback MUST rebuild a github_app context from the signed state claims (providerId, serviceType, ecosystemId, `fallbackReturnTo`) only when there is no `code` and an `installation_id` or `setup_action` is present. It MUST NOT rebuild an OAuth flow, which would have to guess a redirect URI.
- **callback-markup**: The callback MUST use one `role="status"` region for all phases, `aria-live="assertive"` while in error and polite otherwise, `aria-atomic`. Headings are "Already connected" (done) and "Connection not completed" (error, in red), and "Back" MUST call `router.replace(returnTo ?? fallbackReturnTo)`. `fallbackReturnTo` defaults to `FALLBACK_RETURN_TO`.

### Destinations and feature (IntegrationsFeature, destinations, first-read)

- **dest-rows**: `useIntegrationDestinations(workspace)` MUST withhold the rows until the personas and products reads have settled, and the workspace's own resolution MUST NOT gate them. The rows are, in order: the workspace ("Org Integrations" for an organization, otherwise "My Integrations", sublabel the workspace name), the personas sorted by name (sublabel the slug), then the products (sublabel the identifier). Products MUST skip a hub-data ecosystem (`isHubDataEcosystem`).
- **dest-ecosystem-tristate**: A destination's `ecosystemId` MUST be undefined while resolving, null when there is none and a string otherwise. `manageable` MUST be false only on a definitive no.
- **dest-reads**: Personas MUST come from `personasApi.personas.list({workspace})` and products from `ecosystemsApi.listForWorkspace(slug)`, each cached under `integrations::personas::<slug>` and `integrations::products::<slug>`, and the workspace's own ecosystem from `useWorkspaceHubScope`. With no slug a never-settling promise MUST be used.
- **dest-error**: The error MUST be the first of the personas error, the products error or "Couldn't resolve this workspace's own integrations.", and MUST be reported alongside the destinations that did load. A failed re-read behind a resolved ecosystem MUST NOT be reported as a resolution failure.
- **dest-resolve**: `resolveDestination` MUST look a destination up by id and return null for an unknown or empty id. `WORKSPACE_DESTINATION_ID` is `workspace`.
- **dest-transfer-targets**: `useTransferTargets(slug, excludeEcosystemId)` MUST find the workspace in the workspaces list and keep destinations with a string ecosystem that is not the excluded one and are manageable, returning `{targets, error}` with `targets` null while unknown.
- **feature-rail**: `IntegrationsFeature` MUST render a "Destinations" level (id `integrations-destinations`) with a persona, product or workspace icon (building for an organization, person otherwise), a divider only between changes of kind and never trailing, and the empty labels "Loading…", "Couldn't load destinations." and "No destinations.". Choosing or clearing a destination MUST push the URL built by `integrationsSegments`.
- **feature-body**: The body MUST show "Loading…" while destinations load, a hint to select a destination otherwise when none is chosen, "Loading…" while the ecosystem is undefined, a message by kind when it is null ("This persona has no realm yet.", "This workspace has no ecosystem yet.", "This destination has no ecosystem."), `WorkspaceNotManageable` for "Integrations" when not manageable, and otherwise an `IntegrationsPane` keyed by the destination with `workspaceSlug` and a `leaf` of the open config. An unknown destination id MUST be ignored.
- **first-read**: `loadIntegrationConfigs` MUST return an empty list with no ecosystem, turn a forbidden answer into an error "You don't have access to this ecosystem's integrations." with status 403, and rethrow others. `warmIntegrations` MUST prefetch both lists for `ctx.hubEcosystemId ?? ctx.defaultEcosystemId`, do nothing when neither is known, never throw, and leave no failed entry behind.

### Portability (integrationPortability)

- **port-format**: An export MUST be `{kind: "adh.integrations", version: 1, exportedAt (ISO), integrations: [{providerId, name, input, needsSecrets}]}`, serialized as indented JSON with a trailing newline, and named `integrations-YYYY-MM-DD.json` from the local date.
- **port-no-secrets**: An export MUST NEVER contain a secret. `needsSecrets` MUST list the secret field labels of a configFields provider, or the credential shape's secret label only when the row stored a secret, and nothing when it did not. A row whose provider is missing from the catalog MUST still be exported.
- **port-parse**: `parseExport` MUST refuse with these messages: "That file isn't JSON."; "That file isn't an integrations export." (not an object, an array, or the wrong kind); "That export doesn't say which format it is written in." (missing or non-integer version); "That export was written by a newer version of the console (format N)."; "That export is in format N, which this console can no longer read."; "That export has no integrations in it." (not an array); "That export is damaged — some of its integrations are unreadable." (any invalid entry). It MUST read back exactly what `serializeExport` wrote.
- **port-entry-valid**: An entry MUST be valid only when its text fields are strings, `credentialStyle` is "", form_body or basic_auth, `endpoints` and `fields` are string maps, `enabled` is a boolean, `needsSecrets` is a string array and `input.providerId` equals `providerId`.
- **port-identity**: An integration's identity MUST be the provider and the trimmed, lower-cased name (`identityOf`). The provider alone MUST NOT be identity, so a second instance of one provider is not a duplicate.
- **port-split**: `splitImport(doc, existing, knownProviderIds)` MUST return `{toCreate, duplicates, unknownProviders}`. It MUST check duplicates first (including repeats within the document, so a repeated entry is created once), then unknown providers. Duplicates MUST be skipped, never merged.

### URL grammar (parse-path)

- **parse-grammar**: `parseIntegrationsPath(path?)` MUST drop empty segments and read the first as the destination and the second as the config, ignoring anything after, and MUST return an empty selection for no path. The shapes are: nothing, `workspace`, `persona.acme.scout`, `<ecosystemId>`, and `<destination>/<configId>`.
- **parse-segments**: `integrationsSegments(destination?, config?)` MUST return no segments without a destination, the destination alone when the config is empty, and both otherwise; a config without a destination MUST be dropped. Parsing what it returns MUST give back the selection.
- **parse-server-safe**: The grammar MUST be importable without a browser at `@adh-integrations/pane/parse` and MUST NOT be re-exported from the barrel.

### Data views (IntegrationData, ConnectionDataView)

- **data-tables**: `providerDataTables(providerId)` MUST map, in display order: reddit to "Inbox" (data resource `social-notifications`) then "Posts" (crud `integration/integration-bookmarks`, filtered on `sourceProvider`); gmail to "Labels" (`email-labels`); google-photos to "Media" (`media-items`) and "Albums" (`media-albums`); bluesky, mastodon, x, facebook and instagram to "Posts" (`social-posts`) and "Notifications" (`social-notifications`); google-calendar to "Events" (crud `integration/integration-calendar-events`, filtered on `source`); mailchimp to "Audiences" (`integration/integration-audiences`), "Contacts" (`integration/integration-audience-contacts`) and "Campaigns" (`integration/integration-campaign-stats`), all crud and filtered on `provider`; klaviyo to "Lists", "Profiles" and "Campaigns" over those same three crud tables. A crud table MUST be kept only when its key is a known CRUD table, and any other provider (github, for example) MUST have none.
- **data-render**: `IntegrationData` MUST render nothing without tables, a single table directly and several behind a local tab strip, with only the active editor mounted. A tab switch MUST be held behind the unsaved-changes prompt while an editor is dirty. It MUST NOT publish a rail level. Crud tables use `CrudDataView` scoped to the ecosystem.
- **data-connections**: Data tables MUST read connections under `ecosystem:<id>:integration-connections` (no error reporting of its own), filter on `provider`, show a name heading (`displayName`, else `username`, else `externalAccountId`) when more than one connection exists, and show "No ecosystem selected.", "Service unavailable.", "Couldn't load connected accounts." or "No account connected.".
- **data-view**: `ConnectionDataView` MUST page `getConnectionData(connectionId, resource, {cursor})`, ignore a response from a superseded request, show a count line ("N row(s)", with "+" while a cursor remains), "Loading…" when loading with no rows, a "Load more" button and "Couldn't load synced data.". A cell MUST show "—" for null, strings as is and other values as JSON, cut at 80 characters with "…".

### Styles and packaging

- **pkg-sources-css**: `sources.css` MUST hold the two Tailwind directives `@source "./src/**/*.{ts,tsx}";` and `@source "./dist/**/*.js";`, and a host MUST import it once so the pane's classes are generated.
- **pkg-exports**: The package MUST export `.`, `./sources.css`, `./oauth-callback` and `./parse`. The barrel MUST export `IntegrationsFeature`, `IntegrationsPane`, `addressOf`, `mergeFetchedRow`, `warmIntegrations`, the destination hooks and types, the portability functions and constants, `IntegrationsOAuthCallback` and the OAuth store functions, but not the parse grammar.

## Appearance

- **Layout**: A two-level rail (Destinations, then Integrations) with the detail beside it; the detail is a stack of cards (provider info, Configuration, optional webhook, "What this does", connected accounts, synced data).
- **Dialogs**: The picker has a fixed `h-[32rem]` frame so filtering does not resize it. Dialogs take a host `dialogSurfaceClassName` because they portal to the document body.
- **Colour and type**: The source uses the host's design tokens (`apt-text`, `apt-text-muted`) and sdk components; it sets no colours of its own beyond green for an ok test and red for errors and warnings. It does not state sizes, radii or shadows.
- **Styling**: Tailwind classes, generated through `sources.css`; `class-variance-authority` and lucide icons are dependencies.

## States

| State | Appearance change |
|-------|------------------|
| Default | List of rows with the bar enabled for the actions that have a target |
| Loading | "Loading…" in the list and detail until both reads finish |
| Load error | Load-error empty state with a "Try again" button; list label "Couldn't load integrations." |
| Empty | "No integrations yet." |
| Selecting | Select reads Done, tick boxes drawn, bulk verbs armed |
| Busy | A bulk verb or save or connect in flight; its button shows the progress label and dialogs do not close |
| Dirty | Save enabled (saved mode); blocked reason shown once touched |
| Blocked | Verb disabled with its reason (test, transfer, save) |
| Result | Inline test rows, import report, transfer report with Dismiss |
| Callback working / done / error | "Finishing your connection…" / "Already connected" / "Connection not completed" in red |

## Accessibility

- The action bar is labelled "Integration actions".
- The picker filter is a combobox with `aria-activedescendant` over a listbox "Services" of options; the gear button has `aria-haspopup="dialog"`.
- Every field has a label bound by `htmlFor`; the name field is `int-name` and the transfer select `int-transfer-target`.
- The test report, the blocked reasons, Plaid Link's line and the callback use `role="status"`; the callback uses one region whose `aria-live` is assertive on error and polite otherwise.
- The webhook rotation failure is announced, not only painted.
- Secret inputs are password fields with `autoComplete` of new-password or off.
- External links use `rel="noopener noreferrer"`.
- The source does not state a minimum tap target.

## Conformance Test Vectors

| ID | Requirements | Input | Expected |
|----|-------------|-------|----------|
| pane-001 | pane-address | Test "uses the rdid when the row has one": row `{rdid: "integration.postmark.main", id: "uuid-1"}` | `addressOf` is `integration.postmark.main` |
| pane-002 | pane-address | Test "falls back to the uuid for a row with no canonical mapping" and "gives two unmapped rows two different addresses": rows with rdid null and ids `uuid-9`, `uuid-a`, `uuid-b` | Address is the id; the two unmapped rows have different addresses |
| pane-003 | pane-merge-fetched | Test "keeps the deep-linked row when it and a list row are BOTH unmapped": list row `uuid-list` and fetched row `uuid-deep`, both rdid null | Both rows are present |
| pane-004 | pane-merge-fetched | Tests "does not duplicate a row the collection already carries", "sorts by name…" and "returns the collection untouched when there is no fetched row" | No duplicate; result sorted `Alpha`, `Zulu`; null fetched returns the collection |
| pane-005 | parse-grammar | Test "drops empty segments rather than reading them as a destination": `["", "eco-1", ""]` and `["", "eco-1", "cfg-1"]` | `{destinationId: "eco-1"}` and `{destinationId: "eco-1", configId: "cfg-1"}` |
| pane-006 | parse-grammar | Test "ignores anything past the instance id": `["eco-1", "cfg-1", "extra"]` | `{destinationId: "eco-1", configId: "cfg-1"}` |
| pane-007 | parse-segments | Tests "yields the destination alone when the instance is closed", "drops the instance with its destination" and "round-trips every shape": `("eco-1", null)`, `(null, "cfg-1")` | `["eco-1"]`; `[]`; every accepted selection parses back to itself |
| pane-008 | port-identity, port-split | Tests "reads a name that differs only in case or padding as the same integration" and "is the provider AND the name": existing `GitHub (acme)`, import `  github (ACME) ` | One duplicate, nothing to create; the same name under another provider is a different identity |
| pane-009 | port-identity, port-split | Test "does NOT treat a second instance of the same provider as a duplicate": existing `GitHub (acme)`, import `GitHub (beta)` | `GitHub (beta)` is created |
| pane-010 | port-split | Tests "creates a document that repeats itself exactly once" and "separates a provider this deployment does not have": two identical `Vercel` entries; provider `retired` | One to create and one duplicate; the `retired` entry is in `unknownProviders` and not created |
| pane-011 | port-no-secrets | Test "NEVER puts a secret in the file" and "names the secret the operator will have to re-enter" | The serialized text never holds a `clientSecret` value (the parsed `clientSecret` is `""`); a github-app row that stored a secret lists `needsSecrets` of `["Private key"]`, a provider with several secret fields lists each label, and a row that stored none lists `[]` |
| pane-012 | port-parse | Tests "refuses a file that is not JSON…", "refuses valid JSON that is some other document", "refuses a format it does not know…", "refuses a document whose integrations are unreadable" and "reads back exactly what was written" | `<!doctype html>` throws "That file isn't JSON."; `{"name":"my-app","version":"1.0.0"}` and a version of 99 are refused with their port-parse messages; a written document reads back equal |
| pane-013 | callback-store-read | Tests "refuses an oauth stash with no redirect_uri to echo" and "refuses an oauth stash whose redirect_uri is blank": an `authMethod: "oauth"` stash stored with no `redirectUri`, then one with a blank `redirectUri` | `readPendingConnect(state)` is null for both |
| pane-014 | callback-store-read, callback-store-keys | Tests "round-trips a github_app context, hash and query intact", "round-trips an oauth context with its redirect_uri", "keys by state…", "returns null rather than throwing on a corrupt entry", "refuses an auth method that does not use the redirect round-trip" and "does not demand a redirect_uri of github_app": stash a github_app context (return address with query and hash), an oauth context under another state, a corrupt string, and an unknown `authMethod` | Each context reads back equal under its own state (`a` and `b` independent); the corrupt entry and the unknown method give null; a github_app with no `redirectUri` is still read |
| pane-015 | callback-store-tombstone, callback-store-present | Tests "clears a consumed entry so a replayed callback can't re-fire it", "outlives the stash it replaces, which is what makes a replay recognizable", "is per state…", "is true for a key that was written but cannot be read back" and "is true for a stash rejected only by the returnTo check": stash, clear, mark consumed; an unreadable string; a stash with an unsafe `returnTo` | After clear, `readPendingConnect` is null and `hasPendingConnect` is false while `wasPendingConnectConsumed` is true; spending state `a` leaves `b` unspent; an unreadable or `returnTo`-rejected stash is still present (`hasPendingConnect` true) while `readPendingConnect` is null |
| pane-016 | callback-return-to | Tests "keeps the query and the hash…", "is just the path when there is nothing else to carry", "refuses a protocol-relative pathname, which a leading-slash check accepts", "is origin-relative, so it can never send the visitor to another site" and "names the family entry point and the fragment that reopens the surface": the address is `/acme/repos?workspace=acme#connections`, then `/settings/integrations`, then a `//host` path | `currentReturnTo()` is `/acme/repos?workspace=acme#connections`, then `/settings/integrations`, then `FALLBACK_RETURN_TO`; it always starts with a single `/`; `FALLBACK_RETURN_TO` is `/home#connections` and `CONNECTIONS_HASH` is `#connections` |
| pane-017 | callback-spent | Tests "clears the stash when a connect the backend ANSWERED throws", "keeps the stash when the connect never reached the backend" and "keeps the stash when the backend fails with a 5xx": github_app stash, `installation_id=42`, `connect` rejecting with a 422 "installation already claimed", then `TypeError("Failed to fetch")`, then a 503 "backend restarting" | The 422 message is shown, the stash is cleared, no tombstone is written, and `reportUnexpectedAuthError` is called with feature `integration-oauth-callback` and step `github_app`; the fetch failure and the 503 show their messages and keep the stash with no tombstone |
| pane-018 | callback-spent | Tests "renders the already-connected conflict as the success it is" and "still reports the conflict that names an installation as a failure": `connect` rejecting with a 409 "already connected to 'github-app' (code)", then a 409 "installation 42 is already connected elsewhere; disconnect it there first" | First: heading "Already connected", no "Connection not completed", nothing reported, stash cleared, tombstone holds the return address, no `router.replace`. Second: heading "Connection not completed" with the message, no tombstone |
| pane-019 | callback-ladder, callback-retry | Tests "asks an unauthenticated visitor to sign in, without calling connect", "waits for the session to hydrate before deciding anything", "refuses a state minted for a different account, and can change its mind" and "finishes the connect when the session arrives after the first pass said it hadn't": a signed-out session, a loading session, a session for `cus-2` against a state whose `customerId` is `cus-1`, then each rerendered with the session `cus-1` | Signed out shows "session isn't active"; loading shows the status region and keeps the stash; the other account shows "started from a different account"; none calls `connect`. After the rerender with `cus-1`, `connect` runs once and `router.replace` goes to the return address |
| pane-020 | callback-connect | Tests "exchanges the code, echoing the exact redirect_uri that was sent", "sends no redirect_uri for an oauth_instance connect, which never had one", "reports a missing code, and keeps the stash the retry needs" and "says an owner must approve…": oauth stash for slack with `code=abc`; oauth_instance stash for jira with `code=xyz`; an oauth stash with no `code`; a github_app stash with `setup_action=request` | `connect` receives `{type: "oauth", providerId: "slack", serviceType: "messaging", ecosystemId: "eco-1", code: "abc", redirectUri: <stashed>, state}`; the jira call has `type: "oauth_instance"`, the code and the state and no `redirectUri` property; a missing code shows "missing its authorization code" with the stash kept and no call; `setup_action=request` shows "an owner has to approve it", no call, stash kept |
| pane-021 | callback-recover, callback-ladder | Tests "rebuilds its context from the signed state when the stash is another origin's", "does not rebuild an OAuth flow, which would have to guess a redirect_uri", "reports an unreadable stash rather than rebuilding a github_app connect over it" and "refuses a state older than the window…": no stash and `installation_id=99`; no stash and `code=abc` with claims for slack; a stash of `{ not json` with `installation_id=42`; a state whose `iat` is 11 minutes old | The first calls `connect` with `type: "github_app"`, provider, service type and ecosystem from the claims, `installationId: "99"` and the state, then replaces to `/home#connections`; the `code` case shows "expired or was already used" and does not connect; the unreadable stash shows "saved details are unreadable" and does not connect; the old state shows "request has expired" and does not connect |
| pane-022 | callback-success, callback-ladder | Tests "files the installation and routes back to the whole URL it started from", "recognizes a replayed callback instead of re-POSTing a connect that already worked", "remembers where a spent connect came from, so a replay's Back is not a guess" and "falls back rather than trusting a tombstone from before it carried an address": a github_app stash with return address `/acme/repos?workspace=acme#connections` and `installation_id=42`, rendered twice; a tombstone of `1` | The first render connects once and replaces to the whole return address; the replay shows "already set up" under "Already connected" with `connect` still called once and nothing reported, and "Back" replaces to the stored address; a `1` tombstone makes "Back" replace to `/home#connections` |
| pane-023 | draft-store | Tests "round-trips the non-secret fields through save + load", "never persists clientSecret or secret fields[*] values", "listDrafts returns only the providers saved under that ecosystem", "clearDraft removes the saved draft" and "returns null (not throw) on malformed JSON in storage": a draft for `sendgrid` named "My SendGrid" with `clientId` `client-123`, scopes `read write`; a draft whose `clientSecret` and `fields.apiKey` hold secrets and whose `fields.region` is `us-east`; drafts for sendgrid and postmark under `eco-1` and twilio under `eco-2` | Name, client id, scopes, auth URL and provider id come back; the stored JSON never contains the secret values, `clientSecret` and `fields.apiKey` load as `""` and `fields.region` stays `us-east`; `listDrafts("eco-1")` gives postmark and sendgrid and `listDrafts("eco-2")` gives twilio; after `clearDraft` the load is null; malformed JSON loads null without throwing |
| pane-024 | first-read | Tests "writes the configs and the catalog the pane reads, scoped to the hub ecosystem", "falls back to the default ecosystem when the workspace has no hub ecosystem", "does nothing when the workspace has no ecosystem" and "never throws when a loader fails, and leaves no failed entry behind": `warmIntegrations` with hub `eco-hub` and default `eco-default`; hub null; both null; both loaders rejecting with `boom` | The configs are cached under `ecosystem:eco-hub:integrations` (the catalog under `integrations:providers`) and loaded for `eco-hub`; with no hub the default `eco-default` is loaded; with neither nothing is called and the query cache stays empty; with failing loaders the call resolves and no query entry exists |
| pane-025 | pane-provider-filter | Tests in `IntegrationsPane.filter.test.tsx`: catalog of stripe and postmark, configs "Stripe live" and "Postmark"; `providerIds` of `["stripe"]` (and a deep-linked postmark config "Postmark deep link"); then `providerIds` omitted | Only "Stripe live" is listed and the add picker is handed exactly `["stripe"]`; the deep-linked postmark config does not appear; with no filter both rows are listed |
| pane-026 | pane-bar, pane-select-mode, pane-targets, pane-level | Tests in `IntegrationsPane.bar.test.tsx`: three configs (two github-app rows "Acme apps" and "Beta apps" and the postmark row "Mail"), a `workspaceSlug` and one transfer target | Add, Remove, Select, Export, Import, Test and Transfer are all on the bar and exactly one button is named "Add integration" (the gear). With nothing selected Remove, Export, Test and Transfer are disabled while Add and Import are enabled. Clicking Select removes "Select", shows "Done" and three checkboxes, with Remove still disabled until "Acme apps" is ticked, after which all four verbs are enabled |
| pane-027 | pane-remove, pane-bulk-test, pane-bulk-isolation | Tests in `IntegrationsPane.bar.test.tsx`: tick "Acme apps" and "Beta apps" and press Remove; select only "Acme apps" and press Remove; tick "Acme apps", "Beta apps" and "Mail" (Postmark is not testable) and press Test with `testProviderConfig` answering ok "Reached GitHub." for `c1` and not ok "GitHub refused the private key." for `c2`; then `testProviderConfig` throwing `Network unreachable` for `c2` | The confirmation reads "Remove 2 integrations?" and nothing is deleted until Delete, then `deleteProviderConfigById` is called for `c1` and `c2`; with one row it reads `Remove the "Acme apps" integration?`; `testProviderConfig` is called for `c1` and `c2` only and both summaries show; when `c2` throws, "Reached GitHub." and "Network unreachable" both show |
| pane-028 | pane-bulk-export, pane-bulk-import, pane-bulk-transfer | Tests in `IntegrationsPane.bar.test.tsx`: Export with "Acme apps" ticked; Import of a file holding github-app "Acme apps" (already here), github-app "Gamma apps" and bitbucket "Legacy" (no such provider); Transfer of "Acme apps" with one target `e2` and `transferProviderConfig` answering 2 connections; and a pane with no `workspaceSlug` | `saveTextFile` is called once with a name matching `integrations-YYYY-MM-DD.json` and a document of kind `adh.integrations` whose one entry is "Acme apps", with `needsSecrets` of `["Private key"]` and an empty `clientSecret`; Import calls `createProviderConfig` once, shows "Imported Gamma apps.", lists "Acme apps" under "Already here, skipped" and "Legacy" under "No such provider in this console"; the dialog shows Cancel and a combobox with `e2` selected, Transfer calls `transferProviderConfig` with `c1` and `{targetEcosystemId: "e2"}` and shows "Transferred 1 integration, with 2 connected accounts."; with no `workspaceSlug` there is no Transfer button |
| pane-029 | pane-level, add-picker, add-picker-keys | Test in `IntegrationsPane.gear.test.tsx` (picker stubbed as a dialog): click the "Add integration" gear on a pane with a github-app catalog; tests in `AddIntegrationModal.test.tsx` with Twilio, Postmark and SendGrid: type `sms` in "Filter services"; press ArrowDown twice then Enter | The gear has `aria-haspopup="dialog"` and clicking it opens the picker; the rows are alphabetized Postmark, SendGrid, Twilio; `sms` leaves only Twilio (it matches the subtitle "SMS and voice messaging"); after two ArrowDowns focus stays in the filter and Enter opens the Twilio dialog showing Twilio's description |
| pane-030 | add-configure, add-drafts, add-picker-keys | Tests in `AddIntegrationModal.test.tsx`: open Twilio from the picker; the OK button reads "Add Integration" and is disabled until Name `My Twilio` and "Account SID" `AC123` are filled; Enter pressed in "Account SID"; Enter pressed in an empty "Name"; a saved draft for sendgrid under `eco-1`; Cancel in the Twilio dialog | `createProviderConfig` is called once with `providerId: "twilio"` and name "My Twilio", then `onAdded` receives the saved row, `onOpenChange(false)` is called and the Twilio dialog is gone; Enter in the filled form creates once and Enter on the empty form creates nothing; the picker shows "unfinished integration" with a Resume button; Cancel closes only the Twilio dialog, returns to the "Add integration" picker and adds nothing; the Twilio dialog does not repeat the "What this does" card |
| pane-031 | detail-submit-gate, detail-submit-quiet | Tests in `IntegrationDetailView.test.tsx` (saved row "My Acme", api_key provider with required config field "Token"): unedited; Name changed to "My Acme Renamed" and back; "Token" set to `xyz789` then blank; Name set to two spaces; a loaded row with an empty name; a blank Add form; Add form with only Name "My Acme" | Save is disabled unedited and enabled by the rename (disabled again when reverted); a Token edit enables it and clearing Token disables it with "Token is required."; a blank name shows "A name is required."; the untouched invalid loaded row and the blank Add form show no reason; the Add form with only a name shows "Token is required." and keeps "Add Integration" disabled; Save calls `updateProviderConfig` with `name: "My Acme"` and `fields: {token: "xyz789"}` and then disables itself again |
| pane-032 | detail-github-app-prefetch, detail-credential-shape, detail-connections-methods, connect-github-app-absent | Tests in `GithubApp.test.tsx`: the form for a github-app provider; Add with Name `ADH deploys`, "App ID" `123456` and a PEM key; `adoptInstallations` rejecting; a saved github_app row | The form has "App ID" and a "Private key" textarea (empty value) and no "Client ID", "Client secret", "Scopes" or "Advanced"; an empty App ID shows "App ID is required."; Add calls `createProviderConfig` once (never `updateProviderConfig`), then `onSaved` with the row and `adoptInstallations("github-app", {…})` without being asked, and the row is saved even when adopt rejects; a saved row shows no "Connect account" or "Continue to GitHub App" button and no "Connected accounts" section, and `listConnections` and `adoptInstallations` are not called on mount |
| pane-033 | detail-test, detail-test-report | Tests in `GithubApp.test.tsx`: Test on an Add form with credentials; on an Add form with no credential; on a saved row (config id `cfg-1`, ecosystem `eco-1`) answering "2 accounts reachable." with notes "Connected acme." and "someone was already connected."; after the private key is changed; a refusing answer; an answer that adopted accounts; a request that throws "integration not found"; a provider that is not testable | `testProviderCredentials("github-app", {…})` is called and nothing is created or adopted; with no credential Test is disabled and "Enter a credential to test." shows; the stored row calls `testProviderConfig("eco-1", "cfg-1")` and shows the summary and both notes; after a key change Test is disabled with "Save your changes before testing them."; a refusal renders in red (`text-apt-red`); `onAdopted` fires only when the answer adopted something; a thrown request shows its message; a non-testable provider draws no Test button |
| pane-034 | detail-webhook | Tests in `IntegrationDetailView.webhook.test.tsx` (postmark, saved `cfg-1` in `eco-1`): a webhook with URL, instruction, secret `whsec_ecoOneOwnCredential` and header `X-Adh-Webhook-Secret`; the same with a null secret; a null webhook; confirm declined; confirm accepted; `rotateWebhookSecret` rejecting `rotation refused`; a second click while one rotation is in flight; the add-mode form | The card shows the URL, the provider-setting instruction, the header name and the secret with "Generate a new secret"; "Copy webhook URL" writes exactly the URL and "Copy webhook secret" writes exactly the secret; with a null secret the "no secret is stored" warning shows, no secret copy button exists and the button reads "Generate a secret"; a null webhook shows the "no public base URL configured" and "never suppressed and will be mailed again" text with no URL, no instruction and no rotate button; declining leaves the secret and calls nothing; accepting calls `rotateWebhookSecret("eco-1", "cfg-1")` once (also with no listener) and then `onRotated` with the row; a rejection shows "rotation refused" in an alert, does not call `onRotated`, and re-enables the button, and a later success clears it; the button is disabled while in flight so a second click rotates once; add mode and a provider with no webhook field draw no card |
| pane-035 | dest-rows, dest-error, dest-resolve, feature-rail | Tests in `IntegrationsFeature.test.tsx`: a personal workspace with a product "Acme App"; the same with hub-data children "Personal" (type personal) and "Organization" (type organization); an organization workspace; personas "Zeta" and "Alpha" and a product; a personas read failing with "personas are down"; picking a destination; a destination id that resolves to nothing | Rows read "My Integrations", "Acme App"; the hub-data children are not listed; an organization reads "Org Integrations"; with personas the order is "My Integrations", "Alpha", "Zeta", "Acme App" and the personas read is called with `{workspace: <slug>}` and the products read with the slug; "personas are down" shows alongside the destinations that loaded; picking the workspace pushes `/home/workspace` with `{scroll: false}`; an unknown id shows "select a destination" and reads no configs |
| pane-036 | feature-body, dest-ecosystem-tristate, dest-error | Tests in `IntegrationsFeature.test.tsx`: the workspace destination with the workspace ecosystem `eco-workspace`; a persona with `ownedEcosystemId` `eco-scout`; a persona with `ownedEcosystemId` null; the workspace's ecosystem still resolving; resolution settled empty; a resolution that failed with no answer; a re-read failing behind a resolved ecosystem | The pane mounts on `eco-workspace` (`listConfigs` called with it) and on `eco-scout` for the persona, never the workspace's; a null persona ecosystem shows "no realm yet" with no pane and no read; while resolving it shows the destination row and "Loading…" and not "no ecosystem yet"; settled empty shows "no ecosystem yet" with no read; a resolution failure with no answer shows "Couldn't resolve this workspace's own integrations."; a re-read failure behind a resolved ecosystem does not |
| pane-037 | data-tables, data-render, data-connections, data-view | Tests in `IntegrationData.test.tsx`: `providerDataTables` for reddit, gmail, google-photos, github and each of bluesky, mastodon, x, facebook and instagram; a gmail connection `conn-1` beside a reddit one; a provider with no connection; a bluesky connection and a tab switch while the editor is dirty | reddit yields labels Inbox and Posts over `social-notifications` and `integration/integration-bookmarks`; gmail `email-labels`; google-photos `media-items` and `media-albums`; the five social providers `social-posts` and `social-notifications`; github none; for gmail `listConnections("eco-1")` and `getConnectionData("conn-1", "email-labels", {cursor: null})` run once, show the INBOX row and no CRUD view; no connection shows "No account connected." and reads no data; bluesky shows Posts selected first (reading `social-posts`) and switches to Notifications on click; with a dirty editor the switch waits for the "Discard" prompt and stays on Posts until Discard is chosen |
| pane-038 | audience-settings, connections-settings-dirty, connections-gmail-settings, connections-reddit-settings | Tests in `AudienceSyncSettings.test.tsx` (stored `a1b2c3`; edited to `a1b2c3, zz9`; typed back; a link click) and `ProviderConnections.test.tsx` (gmail stored label `INBOX`, window `0` typed; reddit stored `typescript`, `a` typed; mailchimp and klaviyo `list1` edited to `list1, list2`; Save clicked; the disclosure collapsed) | Untouched forms report clean and an edit reports dirty; typing back to the stored value is clean again; a link click while dirty raises the discard alert ("Discard", "Stay") and passes through when clean; gmail window `0` disables Save, shows "Window must be a whole number of days between 1 and 366." and still reports dirty, while an invalid stored value stays silent until touched; reddit `a` disables Save and shows the message naming `a`; audience edits enable Save; a click on Save calls `patchSettings` once and then Save is disabled again; collapsing the disclosure withdraws the dirty report |
| pane-039 | pkg-exports | `__tests__/exports.test.ts` (which also asserts each declared export subpath has a source target): import `@adh-integrations/pane/parse` and `@adh-integrations/pane/oauth-callback` | `parseIntegrationsPath` and `integrationsSegments` are functions at `./parse`; `IntegrationsOAuthCallback` is a function at `./oauth-callback` |

## Edge Cases

- **Unmapped rows**: A config with no rdid is addressed by its id; two of them must stay distinct in the list, the keys and the URL.
- **Deep link to a filtered-out provider**: A config whose provider is outside `providerIds` is ignored even when the URL names it.
- **Removed rows**: Only rows that actually left are cleared from the selection or unticked; a refused delete stays selected, and its refusal is reported as "<name>: …".
- **Empty import**: A `needsSecrets` list is reported only for entries that were created and have a non-empty list.
- **Same file twice**: The hidden file input's value is cleared so choosing the same file again still fires.
- **Page leaves**: Redirect connects keep the dialog busy because the page is navigating away; a later arrival at the callback finishes the flow.
- **Replay and refresh**: The callback is safe to reload: a spent connect leaves a tombstone, so the replay shows "already connected" without a second connect.
- **Stash lost**: A callback on another origin has no stash; a github_app can be rebuilt from the signed state, an OAuth flow cannot.
- **No storage**: Draft and stash functions swallow storage errors and run with no `window`.
- **Webhook without base URL**: The webhook card tells the operator the deployment cannot build a URL instead of showing a broken one.
- **Gear title**: The pane accepts a `title` prop but does not use it.

## Configuration

`IntegrationsPane` props:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `ecosystemId` | string | none | Ecosystem whose configs are managed |
| `providerIds` | readonly string[] | none | Restricts rows, picker and deep links to these providers; `[]` shows nothing (a billing site passes `["stripe"]`) |
| `levelTitle` | string | `"Integrations"` | Title of the list level |
| `workspaceSlug` | string | none | Enables Transfer and the transfer-targets read |
| `dialogSurfaceClassName` | string | none | Surface class passed to portalled dialogs |
| `title` | string | none | Accepted and unused |
| `help` | node | none | Content of the detail header's help action |
| `leaf` | `TopicLeaf` | none | `{leafId, onSelect}` for URL-driven selection |
| `onChanged` | () => void | none | Called after a successful change |

`IntegrationsFeature` props: `basePath`, `workspace`, `destinationId?`, `configId?`. `IntegrationsOAuthCallback` prop: `fallbackReturnTo` (default `/home#connections`).

Package: peers are hub-api, the adhsdk auth, crud, data, resource and ui packages, next, react and react-dom; dependencies are lucide-react, react-plaid-link and class-variance-authority.

## Deep Linking

| Platform | URL Pattern |
|----------|-------------|
| Apple | Not applicable: no native app uses this package |
| Android | Not applicable: no native app uses this package |
| Web | `<basePath>`, `<basePath>/workspace`, `<basePath>/<destination>` and `<basePath>/<destination>/<configId>`, where a destination is `workspace`, a persona id (the grammar's own comment writes one as `persona.acme.scout`; the rail labels the row with the persona's name and its slug), or an ecosystem id |

The OAuth callback route is mounted by the host (`app/integrations/oauth-callback`, via the `./oauth-callback` export); its URL comes from `oauthCallbackUrl()` in hub-api, and it reads the query parameters `code`, `installation_id`, `setup_action`, `state` and `error`. A flow returns to the address it started from, and `#connections` is the hash that reopens the connections surface.

## Localization

The source has no localization mechanism; all strings are English literals in the components. The main ones are:

| String Key | Default (en) | Context |
|-----------|-------------|---------|
| none (literal) | Integration actions | Bar label |
| none (literal) | Add integration | Gear and picker title |
| none (literal) | No integrations yet. | Empty list |
| none (literal) | Confirm deletion | Remove confirmation |
| none (literal) | Connect <displayName> | Connect dialog title |
| none (literal) | Disconnect account | Disconnect confirmation |
| none (literal) | Finishing your connection… | Callback working |
| none (literal) | Connection not completed | Callback error heading |
| none (literal) | Org Integrations / My Integrations | Workspace destination |
| none (literal) | That export isn't an integrations export. | Import refusal (the other refusals are listed in port-parse) |

Dates use the browser locale (`toLocaleString`) for the last-sync line and the local calendar date for the export filename.

## Accessibility Options

| Option | Behavior |
|--------|----------|
| Reduce Motion | The source has no animation of its own; the sdk components decide |
| Increase Contrast | Not handled in this package; colours come from the host's tokens |
| Differentiate Without Color | Test results carry a text summary and errors carry text, so colour is never the only signal |

## Feature Flags

| Flag Key | Default | Description |
|----------|---------|-------------|
| none | n/a | The source has no feature flags |

## Analytics

| Event | Properties | When |
|-------|-----------|------|
| none | n/a | The source emits no analytics events; failures go to `reportUnexpectedAuthError` (see Logging) |

## Privacy

- **Data collected**: Credentials and configuration the operator types, which are sent to the hub through `integrationsApi`. A client secret, an app private key and an API key are write-only and never read back.
- **Storage**: localStorage keeps drafts of unfinished integrations, with every secret blanked. sessionStorage keeps the pending OAuth connect (provider, service type, ecosystem, redirect URI, return address) under the signed state, and a tombstone after it is spent. Nothing else is stored.
- **Transmission**: Only to the hub API through hub-api; the browser is also sent to the provider for OAuth and to Plaid for Link.
- **Retention**: Drafts remain until saved or discarded. The stash is removed once the backend consumed the credential, and the tombstone stays for the browser session.
- **Export**: An export file never holds a secret; it lists the labels of the secrets to re-enter.

## Logging

Subsystem: not applicable (web) | Category: `IntegrationsPane`

The package has no logger. It reports unexpected failures through `reportUnexpectedAuthError` from adhsdk auth:

| Event | Level | Message |
|-------|-------|---------|
| Connect dialog failure | error | feature `integration-connect`, step the auth method |
| Callback failure (not a replayed conflict) | error | feature `integration-oauth-callback`, step the auth method |
| Connections load, sync, disconnect | error | feature `integration-connections`, steps `load`, `sync`, `disconnect` |
| Sync settings save | error | feature `integration-connections`, steps `gmail-settings`, `reddit-settings`, `mailchimp-audience-settings` |

## Platform Notes

- **SwiftUI**: Not applicable: Apple apps do not use this package. A port would hold the configs and catalog in an `@Observable` model, drive the master/detail with `NavigationSplitView`, and keep the callback hand-off in the Keychain or `UserDefaults` rather than a browser store; the export format and the identity rule carry over unchanged.
- **Compose**: Not applicable: this package is not used on Android. A port would use a `ViewModel` with a `StateFlow` of rows, a list-detail scaffold, and `CustomTabsIntent` with an app link back for the OAuth redirect.
- **React/Web**: The source platform. Components are client components with a "use client" barrel; the grammar and the callback are separate entries so a server component can import `./parse` and a route can import `./oauth-callback`. Tailwind classes come through `sources.css`, which a host imports once. Data goes through `useResourceList` and `useResourceItemQuery` with the cache keys named in the requirements, and the shared exit-guard hooks protect unsaved editors. Follow WCAG 2.1 AA for contrast and focus ([WCAG 2.1](https://www.w3.org/TR/WCAG21/)).
- **AppKit / UIKit**: Not applicable: Apple apps do not use this package. A native port starts from an `NSSplitViewController` (macOS) or `UISplitViewController` (iOS) with a source-list table of rows, a form for the detail, and `ASWebAuthenticationSession` for the OAuth round trip in place of the callback page.
- **WinUI 3**: Build the master/detail as a `NavigationView` for destinations beside a `ListView` (`SelectionMode="Single"`, or `Extended` with check boxes while Select is on) of integrations and a `ScrollViewer` detail made of `Expander` cards. Put the verbs in a `CommandBar` with `AppBarButton`s (Add, Remove, Select, Export, Import, Test, Transfer, Save), disabling a button with its reason as a `ToolTip` and `AutomationProperties.HelpText`. Show the picker, configure form, connect, transfer and remove confirmations as `ContentDialog`s (a filter `AutoSuggestBox` over a `ListView` for the picker, with arrow keys moving the selection and Enter on `PrimaryButtonClick`), secret inputs as `PasswordBox`, and test, import and transfer results as `InfoBar`s (`Severity` Success or Error, `AutomationProperties.LiveSetting="Polite"` or `"Assertive"` for the callback result). Open the provider in the default browser with `Launcher.LaunchUriAsync` for OAuth and receive the return through protocol activation, keeping the pending connect in `ApplicationData.LocalSettings` keyed by `state`. Save and open export files with `FileSavePicker` and `FileOpenPicker`. Take colours from Fluent 2 theme resources (`SystemFillColorCriticalBrush` for errors, `SystemFillColorSuccessBrush` for an ok test) so light, dark and high-contrast themes work ([Fluent 2](https://fluent2.microsoft.design/)).

## Reference Implementations

| Platform | Location | Conformance |
|----------|----------|-------------|
| web | `packages/web/packages/pane/src/` | confirmed (1.0.0) |

## Design Decisions

**Decision**: A row is addressed by `rdid ?? id`, and merging a fetched row compares those addresses, never the raw `rdid`.
**Rationale**: Unmapped rows have a null `rdid`, and a raw comparison read `null === null` as the same row and silently dropped the deep-linked one. The tests carry that trap in their names and comments.
**Approved**: pending

**Decision**: The OAuth hand-off is a per-`state` sessionStorage stash plus a tombstone that outlives it, and the stash is cleared only when the backend answered with a status that consumes the credential.
**Rationale**: A reload or replay must not run a second connect, while a network failure, 408, 429 or 5xx must leave the stash so the retry the page invites can work. The tombstone also carries the return address so a replay's Back is not a guess.
**Approved**: pending

**Decision**: github_app has no connect dialog; it connects at save time through a silent installations prefetch and from the Test button.
**Rationale**: Every other method asks the person something at the provider, but a GitHub App's account is already chosen at install time. A dialog would restore the "Connect account, Continue to GitHub" detour. The source comment states this.
**Approved**: pending

**Decision**: Exports hold no secrets and list the labels the operator must re-enter; imports skip duplicates and unknown providers instead of merging or failing.
**Rationale**: An export file moves between people and machines. Identity is provider plus normalized name so that several instances of one provider survive an import.
**Approved**: pending

**Decision**: Bulk verbs settle per row and always re-read the list, even after a failure.
**Rationale**: One failing row must not hide the others' results, and the list must show the true state after a partial success.
**Approved**: pending

**Decision**: The URL grammar is a separate server-safe entry (`./parse`) and is not re-exported from the barrel.
**Rationale**: The barrel is a client module, so a server component that imports the grammar from it would be pulled into the client boundary.
**Approved**: pending

**Decision**: A provider that declares `configFields` is edited through them whatever its auth method.
**Rationale**: Bluesky and Mastodon declare config fields without being api_key, and treating only api_key that way would lose their fields.
**Approved**: pending

## Compliance

| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | Best Practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | Best Practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | Best Practices |
| must-use-platform-secure-storage ([adc.guideline.implementing.security.secure-storage](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/926dff1a-dc12-46a4-b8c1-bdedbc142afd)) | passed | Security |

The grammar, the export format, the draft and OAuth stores, the destinations and the first-read loaders are separate modules from the components, and the components share no logic beyond the types, so separation of concerns passes. Tests cover the store, grammar, portability, first-read, destination, callback, bar, filter, picker, detail and webhook paths; the status is partial because `integrationBulkActions.ts`, `ConnectAccountDialog.tsx`, `PlaidLinkLauncher.tsx` and `ConnectionDataView.tsx` have no test file of their own. Every failure path in the source shows a message or reports through `reportUnexpectedAuthError`. Secrets are never stored in the browser: the draft store blanks them, the export holds none, and the secret inputs are write-only.

## Change History

| Version | Date | Author | Summary |
|---------|------|--------|---------|
| 1.0.1 | 2027-01-01 | Mike Fullerton | Compliance cites guideline rules in place of the retired compliance checks |
| 1.0.0 | 2026-12-03 | Mike Fullerton | Initial creation from @adh-integrations/pane |
