
| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `model` (view prop) | `MailBrowserModel` | required | The model the view reads and drives. |
| `client` (model constructor) | `DesktopMailClient` | required | The source of accounts and messages. |
| `MAIL_BROWSER_PAGE_SIZE` | number | 200 | The `limit` passed to `messages()`; a constant, not an option. |

