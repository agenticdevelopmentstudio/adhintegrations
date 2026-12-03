
The view styles itself with inline `CSSProperties`; it has no stylesheet. Sizes are CSS pixels.

- **Corner radius**: 6px on each row button.
- **Padding**: account pane 8px; account row 6px × 8px; message row 8px × 10px; reader pane 16px; error and loading text 8px.
- **Font**: inherited family; 13px base size; reader subject 18px; sender 600 weight; row buttons use `font: inherit`.
- **Background**: transparent, except the selected row, which uses `var(--desktop-selection, rgba(0, 122, 255, 0.18))`.
- **Foreground/Text**: inherited colour (row buttons use `color: inherit`); the error uses `var(--desktop-error, #c62828)`; empty-state text, loading text, snippet and reader meta lines use reduced opacity of 0.7, 0.7, 0.7 and 0.8, and the reader prompt uses 0.6.
- **Border**: 1px solid `var(--desktop-separator, rgba(128, 128, 128, 0.3))` on the right of the account pane and of the message pane. Row buttons have no border.
- **Shadow**: none.
- **Min/Max size**: root grid columns 200px, 320px and 1fr; height 100%; each pane has `minHeight: 0` and `overflowY: auto`. The snippet is one line, clipped with an ellipsis.

No font stack is set, so the page's own font applies. Spacing and text sizes here are the source's own values; the HIG and WCAG have no prescribed value for them (see the Windows guidance in Platform Notes for Fluent 2 equivalents).

