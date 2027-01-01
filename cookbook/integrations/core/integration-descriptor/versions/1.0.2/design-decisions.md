
**Decision**: Apple expresses parts as dedicated types (`ConnectionPart`, `SyncPart`, `ModelAccessPart`) while web uses inline object shapes.
**Rationale**: Both sources name the same five parts. Swift gives each its own type so it carries its own conformances; the TypeScript interface keeps them inline. The shared contract is the field names and the value sets.
**Approved**: pending

**Decision**: Boolean parts default to false on Apple and are optional on web.
**Rationale**: The Swift initializer declares `operationalUI: Bool = false` and `configurationUI: Bool = false`; the TypeScript interface declares `operationalUI?: boolean`. The code and tests do not yet read an absent web flag as false, so whether a port must treat absent and false the same is open (see the decision on reading an absent web flag below).
**Approved**: pending

**Decision**: `provider` is not validated at construction.
**Rationale**: The web function `missingProviders` is documented as "Pure: the caller supplies the catalog's ids", and the catalog check lives in a test against `catalog/providers.json`. Keeping the check outside the type keeps the descriptor free of catalog I/O.
**Approved**: pending

**Decision**: Built-in descriptors are specified in the [adhintegrations.ingredient.integrations.core.descriptors](cookbook:913155f7-486b-4be6-bbc8-38fede2ed3ce) ingredient, not here.
**Rationale**: `gmailMail`, `hubMail` and the `all` list are data using this type. The vectors here use local fixture descriptors, so a change to the built-in data does not break this ingredient.
**Approved**: pending

**Decision**: The Apple module has no `missingProviders`; a misspelled Apple provider is caught only by a test in the module.
**Rationale**: The source has no Apple counterpart, and this ingredient does not require one. Adding one needs new code and a test.
**Approved**: pending

**Decision**: Whether a consumer must read an absent web `operationalUI` or `configurationUI` as false.
**Rationale**: Apple defaults both flags to false; web leaves them undefined. No code or test in this repository reads an absent flag, so a requirement that absent means false would be unbacked. Settling it needs a consumer or a helper plus a test.
**Approved**: pending
