
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | best-practices |
| should-validate-sanitize-escape-in-order ([adc.guideline.implementing.security.input-validation](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/4ca8a3d5-cdcc-4f74-a2ec-3a198608b419)) | partial | security |
| must-make-user-facing-strings-localizable ([adc.guideline.implementing.internationalization.localization](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/57cbdb9d-4cf7-4a39-bdd8-99d28be983ca)) | failed | internationalization |

`MailCommandLine` keeps parsing and formatting apart from the transport by taking an injected `MailClient` and output closures, so should-separate-ui-logic-and-data passes. `MailCommandLineTests` asserts every command, the main usage-error paths, the exit statuses and the text and JSON forms, so must-unit-test-business-logic is partial. and the vectors derived from the source (mailcli-038 to mailcli-046) are asserted by no test; no vector covers `single-dash-positional`, `list-any-label-with-query`, `one-client-call`, `no-shared-state` or the UTF-8 failure path of `json-encoding`. Every thrown error is mapped to a status and a message on `stderr`, so should-return-typed-errors passes. Input sanitization is partial: limits, dates and blank queries are validated, but account names, label names and ids are forwarded unmodified for the client and service to validate. must-make-user-facing-strings-localizable fails because every user-facing string is English text in the source, with no externalization; this is a deliberate property of a developer command line, recorded under Localization and in Design Decisions.

