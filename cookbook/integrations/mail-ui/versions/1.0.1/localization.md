
Not applicable as a mechanism: the strings are fixed English text in source and the dates use `toLocaleString`, which follows the browser locale. The strings are:

| String Key | Default (en) | Context |
|-----------|-------------|---------|
| (none) | No mail accounts are connected. Connect Gmail on the hub to read it here. | Empty account pane |
| (none) | Loading… | Empty message list while loading; reader while a message loads |
| (none) | (unknown sender) | Null sender in a row or the reader |
| (none) | (no subject) | Null subject in a row or the reader |
| (none) | Select a message to read it. | Reader with no message selected |
| (none) | Sign in again to read your mail. | 401 or 403 failure |
| (none) | Mail could not be loaded. | Failure that is not an `Error` |
| (none) | Mail accounts, Messages, Message | Landmark labels |

