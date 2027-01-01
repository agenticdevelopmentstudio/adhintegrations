
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | partial | best-practices |
| should-make-operations-safe-to-repeat ([adc.principle.idempotency](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/39c2d053-006f-42c9-9db4-d991c1688024)) | passed | reliability |
| must-detect-corrupt-data ([adc.guideline.implementing.security.input-validation](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/4ca8a3d5-cdcc-4f74-a2ec-3a198608b419)) | passed | reliability |

The store separates concerns well: it holds only SQL and the keyed-upsert and tombstone rules, takes its database by injection, and leaves fetching, parsing, classification, scheduling and status recording to `GmailSyncWorker`, `MailIntegrationService` and the model types. Unit-test coverage is partial: `IntegrationsStoreTests` has 19 tests covering upserts, revival, query filters, ordering, paging, class and date tombstones, labels, connection lookup and cascade, chunked tombstones and the unknown-account error, but none covers a rollback, the action log error paths, a negative `limit` or `offset`, a delete of an unknown row, `deadlineExceeded` or a migration failure, so vectors store-001, store-002 and store-022 to store-038 are derived from the code. Explicit error handling is partial because every error surfaces and `updateSyncState` raises a typed error, but `finishActionLog` returns silently when no row matches. Idempotent operations pass because upserts are keyed and revive tombstones, and a repeated tombstone changes nothing. Data integrity passes because each public write is one transaction and the schema has unique indexes on the message and label keys.

