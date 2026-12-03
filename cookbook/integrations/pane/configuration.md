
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

