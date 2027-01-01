
| Check | Status | Category |
|-------|--------|----------|
| [adc.check.best-practices.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/5ff14706-ab76-5c69-8a69-109919512b76) | passed | best-practices |
| [adc.check.best-practices.unit-test-coverage](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/8c0c971b-350f-55ee-90ef-78b3863de437) | passed | best-practices |

The component does one thing, naming the authentication methods, and holds no credential, I/O or presentation, so separation-of-concerns passes. Unit-test coverage passes: each platform checks the list against `catalog/providers.json`, `AuthMethodTests.swift` asserts the member list, the Swift raw values, the `Codable` form, the failure on an unknown string and set semantics, and `auth-method.test.ts` asserts the list, the type's compile-time narrowing (through `pnpm lint`), the missing runtime guard and set semantics.

