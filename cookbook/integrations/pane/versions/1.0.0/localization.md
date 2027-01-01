
The source has no localization mechanism; all strings are English literals in the components. The main ones are:

| String Key | Default (en) | Context |
|-----------|-------------|---------|
| none (literal) | Integration actions | Bar label |
| none (literal) | Add integration | Gear and picker title |
| none (literal) | No integrations yet. | Empty list |
| none (literal) | Confirm deletion | Remove confirmation |
| none (literal) | Connect <displayName> | Connect dialog title |
| none (literal) | Disconnect account | Disconnect confirmation |
| none (literal) | Finishing your connection… | Callback working |
| none (literal) | Connection not completed | Callback error heading |
| none (literal) | Org Integrations / My Integrations | Workspace destination |
| none (literal) | That export isn't an integrations export. | Import refusal (the other refusals are listed in port-parse) |

Dates use the browser locale (`toLocaleString`) for the last-sync line and the local calendar date for the export filename.

