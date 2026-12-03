import ADHIntegrationsGmailUI
import ADHIntegrationsMail
import Foundation
import Testing

/// The list screens' placeholder line: while loading, when empty, and when loading failed.
@MainActor
struct EmailTouchListPlaceholderTests {
    /// A client whose service answers every request with `response`.
    private func client(answering response: MailResponse) -> MailClient {
        MailClient { _ in try JSONEncoder().encode(response) }
    }

    private func account() -> MailAccount {
        MailAccount(
            id: "a1", email: "ann@example.com", status: .active, lastSyncAt: nil, lastError: nil,
            settings: MailSyncSettings()
        )
    }

    @Test func saysLoadingBeforeTheFirstFetch() {
        let screen = EmailTouchAccountsViewController(client: client(answering: .accounts([])))
        #expect(screen.placeholderText == "Loading…")
    }

    @Test func saysEmptyWhenThereAreNoRows() async {
        let screen = EmailTouchAccountsViewController(client: client(answering: .accounts([])))
        await screen.reload()
        #expect(screen.placeholderText == "No mail accounts are connected. Connect one in the hub.")
    }

    @Test func showsNothingWhenThereAreRows() async {
        let screen = EmailTouchAccountsViewController(client: client(answering: .accounts([account()])))
        await screen.reload()
        #expect(screen.placeholderText == nil)
        #expect(screen.state.rows.map(\.email) == ["ann@example.com"])
    }

    @Test func showsTheErrorWhenLoadingFails() async {
        let screen = EmailTouchMessagesViewController(
            client: client(answering: .failure("The hub is offline.")), account: "a1", title: "ann@example.com"
        )
        await screen.reload()
        #expect(screen.placeholderText == "The hub is offline.")
    }
}
