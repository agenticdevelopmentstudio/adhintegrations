
| Check | Status | Category |
|-------|--------|----------|
| [adc.check.best-practices.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/5ff14706-ab76-5c69-8a69-109919512b76) | passed | best-practices |
| [adc.check.best-practices.unit-test-coverage](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/8c0c971b-350f-55ee-90ef-78b3863de437) | partial | best-practices |

The component does one thing, naming the authentication methods, and holds no credential, I/O or presentation, so separation-of-concerns passes. Unit-test coverage is partial: each platform has one test that checks the list against `catalog/providers.json`, which covers member set, order and the position of `device`, but no test asserts the Swift raw values, the `Codable` form or the failure on an unknown string, and TypeScript has no test of the type's compile-time narrowing.

