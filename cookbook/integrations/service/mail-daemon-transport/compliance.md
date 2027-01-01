
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| must-set-connection-and-read-timeouts ([adc.guideline.implementing.networking.timeouts](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/c3883e6e-3bce-4bb9-a3be-61509a139288)) | partial | access-patterns |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | best-practices |
| must-make-user-facing-strings-localizable ([adc.guideline.implementing.internationalization.localization](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/57cbdb9d-4cf7-4a39-bdd8-99d28be983ca)) | failed | internationalization |

The type does one job (rules around an IPC call) and leaves IPC, decoding and presentation to the host and to `MailClient`, so separation of concerns passes. The test file covers the timeout rules, the failure sentences, the empty reply and the failure path of `send`, but no test asserts `send-returns-reply`, `send-passes-deadline`, `make-client-wraps-send` or `on-failure-default` (vectors 009 and 010), so coverage is partial. Timeouts are named but not configurable: `callTimeout` is a constant and `syncNow` has no deadline at all, so the timeout check is partial. Retry and backoff are deliberately absent (the `send-calls-once` requirement and the no-retry decision), so that check does not apply and is not listed: a retry could repeat a browser sign-in or a Gmail write. The failure sentences are inline English, so the hardcoded-strings check fails.

