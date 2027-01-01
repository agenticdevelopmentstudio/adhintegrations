
A web app (its Email App and its desktop-style Email shell) shows the same hub-synced Gmail the macOS and iOS apps read from their local mirror ([adhintegrations.ingredient.integrations.hub-mail](cookbook:a6442464-e17d-451e-b47a-3be23a2dc753)). The web app keeps no local database, so it does not run a second sync engine: `createHubMailClient` reads the hub API directly and holds what it read in memory for the life of the page.

It is the package `@adh-sdk/hub-mail` (`packages/web/packages/hub-mail/`). It has no runtime dependencies. The host injects one function, `fetchJson(path)`, that resolves a backend path (`/v1/sync/pull?…`, `/v1/integrations/connections?…`) to parsed JSON with the caller's bearer token, so the package never reads tokens, storage or a base URL itself. A host that already has an authed fetch (such as `@adh-sdk/auth`'s `authedJson`) passes it in.

What it does:

- **Accounts** come from `GET /v1/integrations/connections`, paged with `starting_after` until `has_more` is false, keeping the caller's Gmail message connections (`provider` `gmail`, `service_type` `messages`). Each account carries the connection id, a display address, its status and its last error. `accounts()` is not cached: every call refetches the connection list.
- **Messages** come from `GET /v1/sync/pull`. The client pages from no cursor until `has_more` is false, keeps only the two Gmail resources (`integration.integration_email_messages` and `integration.integration_email_labels`), applies each upsert and delete to its snapshot, and remembers the cursor. A later `refresh()` pulls only what changed since.
- **One message** is the snapshot's row for that connection and id, with its full body.

It answers the same three reads the iOS Email App asks of `MailClient` (`accounts`, `messages(account)`, `message(account, id)`), with the same field names the Desktop Email App renders, so the web Email App mirrors the native one.

The public surface, as `createHubMailClient(options)` returns it (types in `types.ts`):

```ts
createHubMailClient(options: { fetchJson: FetchJson; pageSize?: number }): HubMailClient

interface HubMailClient {
  accounts(): Promise<HubMailAccount[]>
  messages(account: string, limit?: number): Promise<HubMailMessageSummary[]>
  message(account: string, id: string): Promise<HubMailMessage | null>
  refresh(): Promise<void>
  reset(): void
}
```

`limit` is a positional argument. `HubMailAccount` is `{ id, email, status, lastError }`; `HubMailMessageSummary` is the field list under **message-summary-fields**; `HubMailMessage` adds `bodyText` and `bodyHtml`.
