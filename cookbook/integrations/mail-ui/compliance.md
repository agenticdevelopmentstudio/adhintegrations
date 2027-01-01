
| Check | Status | Category |
|-------|--------|----------|
| should-separate-ui-logic-and-data ([adc.principle.separation-of-concerns](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/1357be12-5a58-4143-a570-849c114770c5)) | passed | Best Practices |
| must-unit-test-business-logic ([adc.guideline.implementing.testing.testing](cookbook:00bf1936-4bb6-4ba2-ba0a-6fc9a3697cd0/42220186-4305-45cd-8e7d-a8d1172b6fbd)) | partial | Best Practices |

The model, the view and the client interface are separate, and the model and view share no logic beyond the state type. `mail-browser-model.test.ts` (6 tests), `mail-browser-view.test.tsx` (5 tests) and `hub-mail-fit.test.ts` (one type test) cover the main paths; the status is partial because `cancel`, `selectAccount` on the current account, `selectMessage(null)`, selection survival across a reload, the 403 path, a non-Error failure and the reader's fallbacks (null subject, sender, date and body, and an empty recipient list) have no test.

