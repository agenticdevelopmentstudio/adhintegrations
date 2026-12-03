
| Option | Type | Default | Description |
|--------|------|---------|-------------|
| provider | string | none (required) | Catalog provider id |
| connection | ConnectionPart? on Apple, object on web | nil / absent | Auth methods of the connection |
| sync | SyncPart? on Apple, object on web | nil / absent | Where sync runs |
| operationalUI | Bool on Apple, boolean on web | false on Apple, absent on web | Ships a UI for using the data |
| configurationUI | Bool on Apple, boolean on web | false on Apple, absent on web | Ships a UI for connecting and configuring |
| modelAccess | ModelAccessPart? on Apple, object on web | nil / absent | MCP tool names models use |
| connection.authMethods | AuthMethod list | none (required in the part) | `ConnectionPart.authMethods` on Apple (`init(authMethods:)`), `connection.authMethods` on web |
| sync.location | `backend` or `device` | none (required in the part) | Apple: the `SyncPart` case itself; web: `sync.location` |
| modelAccess.mcpTools | string list | none on Apple (required); optional on web | MCP tool names, in the order the tool source registers them |

