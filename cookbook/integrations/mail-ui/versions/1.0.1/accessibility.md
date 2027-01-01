
- **Roles**: the account pane is a `nav` labelled "Mail accounts", the message list a `section` labelled "Messages", the reader an `article` labelled "Message". Each list is a `ul` with `role="list"` and each row is a `button` of `type="button"`; the reader subject is an `h2`.
- **Selection**: the selected account and message are marked with `aria-current="true"` (selection is conveyed by the attribute as well as the background).
- **Keyboard**: every account and message row is a native button, so Tab, Enter and Space operate it; the source adds no custom key handling.
- **Errors**: `state.error`, and a failed message's `messageError` in the reader, are rendered with `role="alert"`, so assistive technology announces them.
- **Loading**: the "Loading…" texts are plain paragraphs with no live region.
- **Click target**: rows are full-width buttons with at least 6px vertical padding on 13px text; the source does not set a 24px or 44px minimum.
- **Contrast**: NEEDS REVIEW: Not implemented in source. Secondary text (snippet, empty-state and reader meta lines) is set by opacity 0.6 to 0.8 over inherited colour, and the selected-row and error colours come from host-supplied `--desktop-*` variables, with fallbacks of rgba(128, 128, 128, 0.3) for separators, rgba(0, 122, 255, 0.18) for the selected row and #c62828 for errors when a host does not define them, so the source cannot say whether any of these meets WCAG 2.1 AA 4.5:1; a contrast measurement on the host's themes would settle it.

