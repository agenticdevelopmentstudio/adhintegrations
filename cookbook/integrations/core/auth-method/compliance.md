
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | passed | best-practices |

The component does one thing, naming the authentication methods, and holds no credential, I/O or presentation, so should-separate-ui-logic-and-data passes. Unit-test coverage passes: each platform checks the list against `catalog/providers.json`, `AuthMethodTests.swift` asserts the member list, the Swift raw values, the `Codable` form, the failure on an unknown string and set semantics, and `auth-method.test.ts` asserts the list, the type's compile-time narrowing (through `pnpm lint`), the missing runtime guard and set semantics.

