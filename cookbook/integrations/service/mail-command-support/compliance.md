
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | failed | best-practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | best-practices |
| should-validate-sanitize-escape-in-order ([adc.guideline.implementing.security.input-validation](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/4ca8a3d5-cdcc-4f74-a2ec-3a198608b419)) | passed | security |

The two enums each do one job, encoding and date-bound parsing, and leave argument handling and printing to `MailToolSource` and `MailCommandLine`, so separation of concerns passes. A search of the repository found no test that references `MailJSON` or `MailDateBound`, so unit-test coverage fails. Failures are explicit: the encoder's errors propagate and a rejected bound is nil, which both callers turn into a message or a failed parse, so explicit error handling passes. Bounds are checked by shape, by calendar reality and by a strict ISO-8601 parse before they reach the store, which is what the should-validate-sanitize-escape-in-order check asks of date input.

