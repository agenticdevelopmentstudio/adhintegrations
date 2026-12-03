import Foundation
import Testing
import ADHIntegrationsCore
@testable import ADHIntegrationsGmail

/// The Gmail mail descriptor names exactly the MCP tools the mail tool source serves,
/// in the same order, so the descriptor and the code cannot drift apart.
struct GmailMailDescriptorTests {
    @Test func descriptorToolsAreTheToolSourceTools() async {
        let served = await MailToolSource(client: ScriptedMail(.ok).client).toolDefinitions().map(\.name)
        #expect(IntegrationDescriptor.gmailMail.modelAccess?.mcpTools == served)
    }
}
