// The mail vocabulary (MailClient, MailRequest, MailResponse, MailSource and
// the records they carry) lives in ADHIntegrationsMail so iOS can link
// it without Gmail. Re-exported here so macOS call sites that import
// ADHIntegrationsGmail keep resolving it.
@_exported import ADHIntegrationsMail
