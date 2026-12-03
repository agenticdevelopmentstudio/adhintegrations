
| Check | Status | Category |
|-------|--------|----------|
| [adc.check.best-practices.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/5ff14706-ab76-5c69-8a69-109919512b76) | passed | Best Practices |
| [adc.check.best-practices.unit-test-coverage](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/8c0c971b-350f-55ee-90ef-78b3863de437) | partial | Best Practices |

Separation of concerns passes: each module holds only data, the Swift side puts each descriptor and the list in its own file, and validation, the auth method type and the type definition stay in sibling files. Unit test coverage is partial: every field of both descriptors, the absent model access on `hubMail`, and the list's contents, order and uniqueness are asserted by the Swift and TypeScript suites, and the Swift catalog test checks that every descriptor provider is listed. The gaps: no test asserts `no-load-side-effects`, no test compares the `mcpTools` order with adhsdk's `MailToolSource` (the literals are only pinned against themselves). The TypeScript `readonly` runtime-immutability gap has no test because the source has no runtime behavior to assert.

