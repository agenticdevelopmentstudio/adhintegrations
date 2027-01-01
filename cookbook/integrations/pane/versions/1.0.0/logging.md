
Subsystem: not applicable (web) | Category: `IntegrationsPane`

The package has no logger. It reports unexpected failures through `reportUnexpectedAuthError` from adhsdk auth:

| Event | Level | Message |
|-------|-------|---------|
| Connect dialog failure | error | feature `integration-connect`, step the auth method |
| Callback failure (not a replayed conflict) | error | feature `integration-oauth-callback`, step the auth method |
| Connections load, sync, disconnect | error | feature `integration-connections`, steps `load`, `sync`, `disconnect` |
| Sync settings save | error | feature `integration-connections`, steps `gmail-settings`, `reddit-settings`, `mailchimp-audience-settings` |

