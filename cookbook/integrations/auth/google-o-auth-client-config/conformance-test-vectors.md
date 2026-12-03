
| ID | Requirements | Input | Expected |
|----|-------------|-------|----------|
| gocc-001 | parse-success, parse-extra-keys-ignored | `{"installed":{"client_id":"abc","client_secret":"xyz","auth_uri":"u"}}` (test `parsesInstalledClientJSON`) | Returns a config equal to `clientId` "abc", `clientSecret` "xyz" |
| gocc-002 | parse-web-client-rejected, parse-error-type | `{"web":{"client_id":"abc","client_secret":"xyz"}}` (test `rejectsWebClientJSON`) | Throws `IntegrationError.invalidSettings` with the exact reason "this is a Web application client; create a Desktop app OAuth client instead" (the existing test asserts only the error type) |
| gocc-003 | parse-installed-keys-required | `{"installed":{"client_id":"abc"}}` (test `rejectsMissingKeys`) | Throws `IntegrationError.invalidSettings` with the exact reason "the OAuth client file has no installed.client_id and installed.client_secret" (the existing test asserts only the error type) |
| gocc-004 | parse-json-object-required | `not json`, `[]` and empty data | Each throws `IntegrationError.invalidSettings("the OAuth client file is not valid JSON")` |
| gocc-005 | parse-empty-values-rejected | `{"installed":{"client_id":"","client_secret":"xyz"}}` | Throws the missing-keys message |
| gocc-006 | parse-installed-keys-required | `{"installed":{"client_id":"abc","client_secret":7}}` and `{"installed":"x"}` and `{}` | Each throws the missing-keys message |
| gocc-007 | parse-installed-wins | `{"installed":{"client_id":"a","client_secret":"b"},"web":{}}` | Returns a config with id "a" and secret "b" |
| gocc-008 | parse-no-trimming | `{"installed":{"client_id":" a ","client_secret":"b"}}` | Returns `clientId` " a " with its spaces |
| gocc-009 | installed-json-shape, installed-json-key-order | `GoogleOAuthClientConfig(clientId: "id", clientSecret: "secret").installedJSON()` | The bytes `{"installed":{"client_id":"id","client_secret":"secret"}}` |
| gocc-010 | installed-json-round-trip | `installedJSON()` of a config with id "id-1.apps.googleusercontent.com" and secret "GOCSPX-secret", fed to `parse(json:)` (test `savingTheClientFormSendsItAsInstalledJSONAndClearsTheFields`) | Returns a config equal to the original |
| gocc-011 | installed-json-no-validation | `GoogleOAuthClientConfig(clientId: "", clientSecret: "s").installedJSON()` then `parse(json:)` | `installedJSON()` returns data; `parse(json:)` throws the missing-keys message |
| gocc-012 | memberwise-init, value-semantics | Two configs built with the same two strings, one with a different secret | The first two compare equal; the third does not |
| gocc-013 | secret-not-in-errors | Two inputs: the non-JSON body `not json GOCSPX-abc`, and `{"installed":{"client_id":"","client_secret":"GOCSPX-abc"}}` | For each, the thrown reason is the fixed message for that failure and does not contain "GOCSPX-abc" |
| gocc-014 | secret-masked-in-descriptions | `"\(GoogleOAuthClientConfig(clientId: "id", clientSecret: "GOCSPX-abc"))"` (no test asserts this yet) | The text does not contain "GOCSPX-abc" (the source does not yet conform) |

Test traceability: gocc-001 to gocc-003 are the assertions of `GoogleOAuthTests` (target `ADHIntegrationsGmailTests`). gocc-010 is derived from `GmailSettingsModelTests` and the use of `installedJSON()` in `MailIntegrationServiceTests`. gocc-004 to gocc-009, gocc-011 to gocc-014 follow from the source and have no test beside it. Tests to add in `GoogleOAuthTests`: gocc-002 and gocc-003 (assert the reason, not only the type) `rejectsWebClientWithReason` and `rejectsMissingKeysWithReason`; gocc-004 `rejectsNonJSONAndNonObjectRoots`; gocc-005 `rejectsEmptyValues`; gocc-006 `rejectsWrongTypes`; gocc-007 `installedWinsOverWeb`; gocc-008 `doesNotTrimValues`; gocc-009 `installedJSONIsSortedAndShaped`; gocc-011 `installedJSONDoesNotValidate`; gocc-012 `equalityOverBothFields`; gocc-013 `errorsDoNotLeakSecret`; gocc-014 `descriptionMasksSecret`.

