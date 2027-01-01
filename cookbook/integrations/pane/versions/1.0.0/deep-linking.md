
| Platform | URL Pattern |
|----------|-------------|
| Apple | Not applicable: no native app uses this package |
| Android | Not applicable: no native app uses this package |
| Web | `<basePath>`, `<basePath>/workspace`, `<basePath>/<destination>` and `<basePath>/<destination>/<configId>`, where a destination is `workspace`, a persona id (the grammar's own comment writes one as `persona.acme.scout`; the rail labels the row with the persona's name and its slug), or an ecosystem id |

The OAuth callback route is mounted by the host (`app/integrations/oauth-callback`, via the `./oauth-callback` export); its URL comes from `oauthCallbackUrl()` in hub-api, and it reads the query parameters `code`, `installation_id`, `setup_action`, `state` and `error`. A flow returns to the address it started from, and `#connections` is the hash that reopens the connections surface.

