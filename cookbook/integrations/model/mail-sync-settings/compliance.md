
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | best-practices |
| must-detect-corrupt-data ([adc.guideline.implementing.security.input-validation](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/4ca8a3d5-cdcc-4f74-a2ec-3a198608b419)) | partial | reliability |

The type holds shape, defaults, the class gate and the range check, with persistence and sync elsewhere, so separation of concerns passes. `MailSyncSettingsTests` covers the defaults, `allows`, both ranges and their boundaries, the empty-object decode and the partial decode, but not null keys, wrong-typed keys, unknown keys, the encoded key set or the error message text, so unit test coverage is partial. The untested vectors are 010 through 018. Error handling passes because `validated()` throws a typed error with the offending value, and decoding errors propagate. Data integrity is partial because decoding and the initializer accept out-of-range numbers and the guarantee depends on callers invoking `validated()`.

