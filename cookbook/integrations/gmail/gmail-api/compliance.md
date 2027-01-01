
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | best-practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | best-practices |
| should-return-typed-errors ([adc.principle.fail-fast](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/425271ea-92b6-4df6-9a83-94795f1be377)) | passed | best-practices |
| must-paginate-collection-endpoints ([adc.guideline.implementing.networking.pagination](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/49acdf9f-e4cb-4492-a620-809438eefb37)) | passed | access-patterns |
| must-honor-retry-after ([adc.guideline.implementing.networking.rate-limiting](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/c84400d9-83b3-4c4c-83d4-325dfa989202)) | partial | access-patterns |
| should-keep-access-tokens-short-lived ([adc.guideline.implementing.security.token-handling](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/2598f495-1820-47e7-b7e7-ce548d390148)) | partial | security |

Separation of concerns passes because the file holds only the contract, wire types and query builder, while HTTP, retry, pacing and classification live in `GmailRESTClient` and `MailClassifier`. Unit-test coverage is partial: the query builder, the expired cursor, the empty thread and batch limits all have tests, in `GmailMessageParserTests` and `GmailRESTClientTests`, but vectors gmail-api-009, gmail-api-011 and gmail-api-012 (required `id`, optional message fields, required label `type`) and the source-derived gmail-api-013 to gmail-api-015 (part tree, sub-second `now`, zero `windowDays`) have no test. Explicit error handling passes because the one actionable failure has its own type and the rest throw. Pagination passes because both listing results and history carry `nextPageToken`. Rate-limit handling and token lifecycle are partial: this file declares neither, and the behavior lives in `GmailRESTClient` and in whatever supplies its access token, outside the file this ingredient covers.

