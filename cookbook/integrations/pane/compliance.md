
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | Best Practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | Best Practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | Best Practices |
| must-use-platform-secure-storage ([adc.guideline.implementing.security.secure-storage](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/926dff1a-dc12-46a4-b8c1-bdedbc142afd)) | passed | Security |

The grammar, the export format, the draft and OAuth stores, the destinations and the first-read loaders are separate modules from the components, and the components share no logic beyond the types, so separation of concerns passes. Tests cover the store, grammar, portability, first-read, destination, callback, bar, filter, picker, detail and webhook paths; the status is partial because `integrationBulkActions.ts`, `ConnectAccountDialog.tsx`, `PlaidLinkLauncher.tsx` and `ConnectionDataView.tsx` have no test file of their own. Every failure path in the source shows a message or reports through `reportUnexpectedAuthError`. Secrets are never stored in the browser: the draft store blanks them, the export holds none, and the secret inputs are write-only.

