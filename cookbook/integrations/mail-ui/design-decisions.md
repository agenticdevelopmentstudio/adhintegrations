
**Decision**: Both parts live in one package with one recipe, and the model has no framework dependency.
**Rationale**: The model is the tested unit and the view only reads it and calls its actions, as in the Swift recipe; a host can drive the model with another view or none. `useSyncExternalStore` with `subscribe` and `state` is all the binding needs.
**Approved**: pending

**Decision**: `DesktopMailClient` is a structural interface that `HubMailClient` satisfies, not an import of it.
**Rationale**: The source comment says the Desktop "takes no dependency on it; any other mail source can stand in". A type test (`hub-mail-fit.test.ts`) catches drift between the two.
**Approved**: pending

**Decision**: Every load carries a generation, and a result is dropped when a newer load of the same kind has started; `selectAccount` and `cancel` also invalidate message loads.
**Rationale**: A slow answer must never overwrite a newer one. The test "never lets a slow answer overwrite a newer one" is the contract, and a counter needs no support for aborting the client's request.
**Approved**: pending

**Decision**: Errors are written to `state.error` and never thrown, and a 401 or 403 becomes the fixed text "Sign in again to read your mail."
**Rationale**: The view renders a plain alert, and a signed-out customer needs an instruction, not an HTTP error. The model holds no sign-in logic.
**Approved**: pending

**Decision**: A reload keeps the old lists on screen while it runs and the page size is a fixed 200.
**Rationale**: The source clears the lists only in `selectAccount` and when the refreshed list lacks the selection; a reload that blanked the panes would flicker. Paging and a "load more" control are not in the source.
**Approved**: pending

