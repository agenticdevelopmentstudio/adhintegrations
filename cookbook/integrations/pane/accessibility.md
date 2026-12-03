
- The action bar is labelled "Integration actions".
- The picker filter is a combobox with `aria-activedescendant` over a listbox "Services" of options; the gear button has `aria-haspopup="dialog"`.
- Every field has a label bound by `htmlFor`; the name field is `int-name` and the transfer select `int-transfer-target`.
- The test report, the blocked reasons, Plaid Link's line and the callback use `role="status"`; the callback uses one region whose `aria-live` is assertive on error and polite otherwise.
- The webhook rotation failure is announced, not only painted.
- Secret inputs are password fields with `autoComplete` of new-password or off.
- External links use `rel="noopener noreferrer"`.
- The source does not state a minimum tap target.

