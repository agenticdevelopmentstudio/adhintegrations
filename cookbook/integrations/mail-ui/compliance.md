
| Check | Status | Category |
|-------|--------|----------|
| [adc.check.best-practices.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/5ff14706-ab76-5c69-8a69-109919512b76) | passed | Best Practices |
| [adc.check.best-practices.unit-test-coverage](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/8c0c971b-350f-55ee-90ef-78b3863de437) | partial | Best Practices |

The model, the view and the client interface are separate, and the model and view share no logic beyond the state type. `mail-browser-model.test.ts` (6 tests), `mail-browser-view.test.tsx` (5 tests) and `hub-mail-fit.test.ts` (one type test) cover the main paths; the status is partial because `cancel`, `selectAccount` on the current account, `selectMessage(null)`, selection survival across a reload, the 403 path, a non-Error failure and the reader's fallbacks (null subject, sender, date and body, and an empty recipient list) have no test.

