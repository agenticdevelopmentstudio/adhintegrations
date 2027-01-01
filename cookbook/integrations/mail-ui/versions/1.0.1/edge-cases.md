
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

