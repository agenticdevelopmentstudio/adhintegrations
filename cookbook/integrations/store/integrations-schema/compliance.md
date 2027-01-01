
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| must-detect-corrupt-data ([adc.guideline.implementing.security.input-validation](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/4ca8a3d5-cdcc-4f74-a2ec-3a198608b419)) | partial | reliability |
| must-use-platform-secure-storage ([adc.guideline.implementing.security.secure-storage](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/926dff1a-dc12-46a4-b8c1-bdedbc142afd)) | partial | privacy-and-data |

The enum holds only DDL and the migrator call, with reads, writes and tombstoning in `IntegrationsStore` and the row shapes in the record structs, so separation of concerns passes. No test file targets `IntegrationsSchema`; `IntegrationsStoreTests` migrates through the store and covers the unique message key, but not the label key, the defaults, the NOT NULL columns or a second `migrate` call, so unit test coverage is partial. Data integrity is partial because the schema declares no foreign keys or CHECK constraints, so orphan rows and free-text `status`, `type` and `mail_class` values are accepted. Secure data storage is partial because the tables keep addresses, subjects and bodies in plain columns, and protection of the database file is outside this source.

