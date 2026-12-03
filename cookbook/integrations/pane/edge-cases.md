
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

