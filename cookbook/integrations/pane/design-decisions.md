
**Decision**: A row is addressed by `rdid ?? id`, and merging a fetched row compares those addresses, never the raw `rdid`.
**Rationale**: Unmapped rows have a null `rdid`, and a raw comparison read `null === null` as the same row and silently dropped the deep-linked one. The tests carry that trap in their names and comments.
**Approved**: pending

**Decision**: The OAuth hand-off is a per-`state` sessionStorage stash plus a tombstone that outlives it, and the stash is cleared only when the backend answered with a status that consumes the credential.
**Rationale**: A reload or replay must not run a second connect, while a network failure, 408, 429 or 5xx must leave the stash so the retry the page invites can work. The tombstone also carries the return address so a replay's Back is not a guess.
**Approved**: pending

**Decision**: github_app has no connect dialog; it connects at save time through a silent installations prefetch and from the Test button.
**Rationale**: Every other method asks the person something at the provider, but a GitHub App's account is already chosen at install time. A dialog would restore the "Connect account, Continue to GitHub" detour. The source comment states this.
**Approved**: pending

**Decision**: Exports hold no secrets and list the labels the operator must re-enter; imports skip duplicates and unknown providers instead of merging or failing.
**Rationale**: An export file moves between people and machines. Identity is provider plus normalized name so that several instances of one provider survive an import.
**Approved**: pending

**Decision**: Bulk verbs settle per row and always re-read the list, even after a failure.
**Rationale**: One failing row must not hide the others' results, and the list must show the true state after a partial success.
**Approved**: pending

**Decision**: The URL grammar is a separate server-safe entry (`./parse`) and is not re-exported from the barrel.
**Rationale**: The barrel is a client module, so a server component that imports the grammar from it would be pulled into the client boundary.
**Approved**: pending

**Decision**: A provider that declares `configFields` is edited through them whatever its auth method.
**Rationale**: Bluesky and Mastodon declare config fields without being api_key, and treating only api_key that way would lose their fields.
**Approved**: pending

