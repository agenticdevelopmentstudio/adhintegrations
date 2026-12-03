
`@adh-integrations/mail-ui` (`packages/web/packages/mail-ui/`) is the mail browser a web host shows for a signed-in customer's mail: a list of accounts, the selected account's messages and the selected message, side by side. It has two parts and a public surface:

- `MailBrowserModel` (`mail-browser-model.ts`) holds the state and every action. It has no framework dependency. The source comment describes it as "One window's mail browser: accounts, the selected account's messages, the selected message."
- `MailBrowserView` (`mail-browser-view.tsx`) is a React component that reads a model through `useSyncExternalStore` and calls it. The Email App puts one in each window, and a host page can show one on its own.
- `index.ts` exports the types `DesktopMailAccount`, `DesktopMailClient`, `DesktopMailMessage`, `DesktopMailMessageSummary` and `MailBrowserState`, the values `INITIAL_MAIL_BROWSER_STATE`, `MAIL_BROWSER_PAGE_SIZE` and `MailBrowserModel`, and the component `MailBrowserView`.

The model reads mail only through `DesktopMailClient`, an interface of four calls: `accounts()`, `messages(account, limit?)`, `message(account, id)` and `refresh()`. [adhintegrations.ingredient.integrations.hub-mail-web-client](cookbook:6b0f3c52-8e47-4d1a-9a35-2f7c1d9e4a60) (`HubMailClient` from `@adh-integrations/hub-mail`) satisfies it structurally, so this package takes no runtime dependency on it, and any other mail source can stand in. The `Desktop*` type names and the `--desktop-*` CSS variables are the names the code uses.

The model partly mirrors the Swift `MailBrowserModel` ([adhintegrations.ingredient.integrations.mail.mail-browser-model](cookbook:b3edb32d-7473-464b-acfb-c19cdd44e99e)): both hold accounts, the selected account's messages and the open message behind a single object the view only reads and calls. The web model is smaller: it has no mailboxes or labels, no paging beyond one fixed page, no `hasMore`, and it does not mark a message read. Both supersede stale loads with generation counters (`listGeneration` and `messageGeneration` in the Swift model, `#listGeneration` and `#messageGeneration` here). See Platform Notes.

