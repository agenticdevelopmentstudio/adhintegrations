
`@adh-integrations/pane` is the web UI for managing integrations in a console. It is a set of React components, a few framework-free modules and one stylesheet; it has no server of its own and reads and writes only through the client in [integrations](cookbook:45c318d7-dd3e-491c-8811-eb2a3d79bca9) (`integrationsApi`) and the adhsdk data, auth, crud, resource and ui packages.

There are two entry components. `IntegrationsFeature` is the full surface for a workspace: a "Destinations" rail (the workspace itself, its personas and its products) and, for the chosen destination, an `IntegrationsPane`. `IntegrationsPane` manages the integration configs of one ecosystem as a master/detail level: the list, add, remove, select, export, import, test and transfer verbs, and a detail editor for the open row. Around those sit the add-integration picker and the per-provider configure dialog, the connect-account dialog and the connected-accounts manager, synced-data views, Plaid Link, the OAuth and GitHub App callback page, and local drafts of unfinished integrations.

Pieces that do not need a browser are separate so a server component or a test can use them: the URL grammar (`./parse`), the export format, the OAuth hand-off store and the first-read loaders. The package exposes four entries: `.`, `./sources.css`, `./oauth-callback` (the callback component) and `./parse`. The barrel is a client module, so a server component imports the grammar from `./parse` and never from the barrel.

The source is hard-coded English, has no analytics, flags or logging of its own, and stores secrets nowhere in the browser.

