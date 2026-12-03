import Foundation
import Testing
import ADHIntegrationsCore

/// The auth-method recipe's Swift vectors (auth-method-003 through 009).
@Suite struct AuthMethodTests {
    /// auth-method-003
    @Test func allCasesAreTheSevenIdentifiersInOrder() {
        #expect(AuthMethod.allCases.map(\.rawValue) == [
            "oauth", "oauth_instance", "plaid_link", "api_key", "app_password", "github_app", "device",
        ])
    }

    /// auth-method-004
    @Test func rawValuesAreTheWireIdentifiers() {
        #expect(AuthMethod.oauthInstance.rawValue == "oauth_instance")
        #expect(AuthMethod.githubApp.rawValue == "github_app")
    }

    /// auth-method-005
    @Test func initFromTheWireIdentifier() {
        #expect(AuthMethod(rawValue: "plaid_link") == .plaidLink)
    }

    /// auth-method-006
    @Test func initFromTheCaseNameFails() {
        #expect(AuthMethod(rawValue: "plaidLink") == nil)
    }

    /// auth-method-007
    @Test func encodesAsItsIdentifierString() throws {
        let data = try JSONEncoder().encode(AuthMethod.apiKey)
        #expect(String(decoding: data, as: UTF8.self) == "\"api_key\"")
    }

    /// auth-method-008
    @Test func decodingAnUnknownIdentifierThrows() {
        #expect(throws: DecodingError.self) {
            try JSONDecoder().decode(AuthMethod.self, from: Data("\"basic\"".utf8))
        }
    }

    /// auth-method-009
    @Test func equalMembersCollapseInASet() {
        #expect(Set([AuthMethod.oauth, .oauth, .device]).count == 2)
    }
}
