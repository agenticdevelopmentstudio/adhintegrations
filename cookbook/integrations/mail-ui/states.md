
| State | Appearance change |
|-------|------------------|
| Default | Three panes: accounts, messages, reader. |
| Loading (list empty) | "Loading…" in the Messages region until the first messages arrive. |
| Loading (list present) | No indicator: a reload keeps the old messages on screen. |
| No accounts | "No mail accounts are connected. Connect Gmail on the hub to read it here." in the account pane, shown only when not loading. |
| Selected row | Account or message button gets the `--desktop-selection` background and `aria-current="true"`. |
| Message loading | Reader shows "Loading…" only while `messageStatus` is "loading". |
| Message missing | Reader shows "This message no longer exists." |
| Message failed | Reader shows `messageError` with `role="alert"`. |
| No message selected | Reader shows "Select a message to read it." |
| Error | Error text in the Messages region with `role="alert"`, in the `--desktop-error` colour. |
| Pressed | Not applicable: rows are native buttons and the source styles no pressed state. |
| Disabled | Not applicable: the source never disables a control. |
| Focused | Not applicable: the source styles no focus state, so the browser default ring applies. |

