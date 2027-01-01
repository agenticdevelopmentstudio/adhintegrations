
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | Best Practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | Best Practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | Best Practices |
| should-validate-sanitize-escape-in-order ([adc.guideline.implementing.security.input-validation](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/4ca8a3d5-cdcc-4f74-a2ec-3a198608b419)) | partial | Security |
| must-use-platform-secure-storage ([adc.guideline.implementing.security.secure-storage](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/926dff1a-dc12-46a4-b8c1-bdedbc142afd)) | partial | Security |
| should-make-operations-safe-to-repeat ([adc.principle.idempotency](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/39c2d053-006f-42c9-9db4-d991c1688024)) | partial | Reliability |
| must-handle-documented-error-codes ([adc.guideline.implementing.networking.error-responses](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/631b7b61-985a-4f5d-9c44-2cfbfdb9091b)) | partial | Access Patterns |

`should-separate-ui-logic-and-data` passes: `integrations.ts`/`wire.ts` contain zero UI or presentation code — both
files are a plain request-builder layer consumed by a separate presentation layer, per the module's own
top-of-file comment. `must-unit-test-business-logic` is `partial`: `__tests__/integrations.test.ts` covers 42 of the 47 conformance
vectors with passing tests. Vectors `hub-domain-integrations-015` and `-017` (live-only connection
count, first-secret generation) and `-029` (adopt idempotency) are server-side behavior; `-028` is a
compile-time property; `-047` (401 refresh waterfall) belongs to the shared `authedFetch` — all five
are skipped. `should-return-typed-errors` passes: every failure either throws
`AuthHttpError` (via the shared `authedFetch`) or is the explicit `isNotFound`-gated `null` return in
`getProviderConfig`/`getProviderConfigById`; nothing in this file catches and discards an error.
`should-validate-sanitize-escape-in-order` is `partial`: `decodeOAuthStateClaims`'s grammar and field-type checks
(`decode-state-claims-grammar`, `decode-state-claims-field-validation`) are real input validation, and
`isOAuthStateFresh` adds a documented freshness check on top — but neither is authoritative
(`decode-state-claims-never-verifies-signature`), and every write method (`putProviderConfig`,
`createProviderConfig`, `connect`, and the rest) forwards its caller-supplied body with no client-side shape
or charset validation of its own, deferring entirely to the backend. `must-use-platform-secure-storage` is `partial`: the OAuth
client secret and GitHub App private key are never returned in plaintext by this client (`secrets-are-write-only`),
and `integrationsApi` itself persists nothing (`no-client-side-cache`) — but the deliverability
webhook secret is passed through unredacted on every read that carries it
(**webhook-secret-visibility-after-mint**).
`should-make-operations-safe-to-repeat` is `partial`: `adoptInstallations` is explicitly documented safe to call more than
once (`adopt-installations-idempotent`), but `rotateWebhookSecret` is explicitly *not* idempotent by design
(each call mints a new secret), and `connect` sends every repeat call with no idempotency key
(**connect-repeat-call-ordering**). `must-handle-documented-error-codes` is `partial`: every call exposes a status and
optional code for the caller to branch on, and two specific codes are documented by name in this client's own
comments (`404` → `null` for the two get-by-id lookups, `503` → "no worker" for `sync`), but every other
method offers no per-code handling beyond the generic `AuthHttpError` propagation.

