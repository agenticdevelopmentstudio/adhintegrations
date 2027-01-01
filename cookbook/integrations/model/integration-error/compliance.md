
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | best-practices |
| must-make-user-facing-strings-localizable ([adc.guideline.implementing.internationalization.localization](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/57cbdb9d-4cf7-4a39-bdd8-99d28be983ca)) | failed | internationalization |

The enum names failures and words them, with no I/O, storage or presentation, so separation of concerns passes. Tests assert descriptions directly only for `revoked` and `notConfigured` (`MailSyncSettingsTests.errorText`) and, through the stored `lastError`, for `revoked` and `gmail(status: 500, message: "boom")` (`MailIntegrationServiceTests`); the other descriptions are exercised only through the code that throws them, so unit test coverage is partial. Explicit error handling passes because each failure has its own case with a described reason. must-make-user-facing-strings-localizable fails because every sentence is an inline English literal with no externalization.

