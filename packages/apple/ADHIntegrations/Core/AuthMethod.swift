/// How an integration's connection authenticates.
///
/// Copies adhbackend's `AuthMethod` union (`src/adh/src/integration/types.ts`)
/// in its order, plus `device` for integrations that need no hub credential.
public enum AuthMethod: String {
    case oauth
    case oauthInstance = "oauth_instance"
    case plaidLink = "plaid_link"
    case apiKey = "api_key"
    case appPassword = "app_password"
    case githubApp = "github_app"
    case device
}

extension AuthMethod: Sendable, Hashable, Codable, CaseIterable {}
