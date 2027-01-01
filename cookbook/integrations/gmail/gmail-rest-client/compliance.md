
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| should-back-off-with-full-jitter ([adc.guideline.implementing.networking.retry-and-resilience](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/cef41f52-bfc6-4ff0-bb67-eb52521c7391)) | passed | access-patterns |
| must-honor-retry-after ([adc.guideline.implementing.networking.rate-limiting](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/c84400d9-83b3-4c4c-83d4-325dfa989202)) | passed | access-patterns |
| must-handle-documented-error-codes ([adc.guideline.implementing.networking.error-responses](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/631b7b61-985a-4f5d-9c44-2cfbfdb9091b)) | passed | access-patterns |
| must-set-connection-and-read-timeouts ([adc.guideline.implementing.networking.timeouts](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/c3883e6e-3bce-4bb9-a3be-61509a139288)) | partial | access-patterns |
| must-paginate-collection-endpoints ([adc.guideline.implementing.networking.pagination](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/49acdf9f-e4cb-4492-a620-809438eefb37)) | passed | access-patterns |
| must-require-tls-1-2-minimum ([adc.guideline.implementing.security.transport-security](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/5b026378-d418-406a-9aab-6e3f043901af)) | passed | security |
| should-keep-access-tokens-short-lived ([adc.guideline.implementing.security.token-handling](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/2598f495-1820-47e7-b7e7-ce548d390148)) | partial | security |
| should-validate-sanitize-escape-in-order ([adc.guideline.implementing.security.input-validation](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/4ca8a3d5-cdcc-4f74-a2ec-3a198608b419)) | partial | security |
| must-not-log-pii ([adc.guideline.implementing.security.privacy](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/29057cf0-a38b-4c35-8b8b-52e12bf54784)) | passed | privacy-and-data |

Notes on each check:

- **should-separate-ui-logic-and-data**: Only shapes requests and maps responses; quota arithmetic is in `GmailQuotaPacer`, token supply with the caller, parsing in `GmailMessageParser`, chunking in the service.
- **must-unit-test-business-logic**: `GmailRESTClientTests` covers every operation except `message(id:)` and `labels()`, plus retry, backoff, rate-limit, pacing and batch bounds; not token failure, an invalid URL, a non-HTTP response, a non-integer or negative `Retry-After`, a decode failure, a 401, the shared retry counter or concurrent calls (vectors 007, 010, 011, 013, 014, 018 to 020, 029, 032 to 034 and 036 to 047 are derived).
- **should-back-off-with-full-jitter**: Retries are bounded at 6 and backoff is capped at 32 seconds.
- **must-honor-retry-after**: A quota 403 is told apart from a refusal and retried.
- **must-handle-documented-error-codes**: Every failure is thrown; none is swallowed.
- **must-set-connection-and-read-timeouts**: The client sets no timeout and relies on the injected session.
- **must-paginate-collection-endpoints**: Page tokens go out and come back unchanged.
- **must-require-tls-1-2-minimum**: The base URL is fixed HTTPS.
- **should-keep-access-tokens-short-lived**: The token is read once per call and never refreshed or revoked by this client.
- **should-validate-sanitize-escape-in-order**: Path ids are not validated or encoded; see the Design Decision on path ids.
- **must-not-log-pii**: The source never logs.

