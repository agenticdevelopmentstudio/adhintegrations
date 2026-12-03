import ADHIntegrationsGmailUI
import ADHIntegrationsMail
import Foundation
import Testing

/// The message screen's fetch of the full message: what it shows when the fetch fails or is
/// cancelled.
@MainActor
struct EmailTouchMessageLoadTests {
    private func summary() -> MailMessage {
        MailMessage(
            id: "m1", gmailId: "g1", threadId: "t1", account: "a1", from: "ann@example.com",
            to: ["bob@example.com"], cc: [], labels: [], labelNames: [],
            subject: "Lunch", snippet: "Hello…", date: "2026-12-03T12:00:00Z", mailClass: .filed,
            bodyText: nil, bodyHtml: nil, attachments: []
        )
    }

    private func makeScreen(transport: @escaping @Sendable (Data) async throws -> Data) -> EmailTouchMessageViewController {
        EmailTouchMessageViewController(client: MailClient(transport: transport), account: "a1", summary: summary())
    }

    @Test func showsTheFailureAboveTheSnippet() async {
        let screen = makeScreen { _ in try JSONEncoder().encode(MailResponse.failure("The hub is offline.")) }
        await screen.load()
        #expect(screen.loadError == "The hub is offline.")
        #expect(screen.displayedText.hasPrefix("Could not load the full message: The hub is offline.\n\nFrom: "))
        #expect(screen.displayedText.hasSuffix("\n\nHello…"))
    }

    @Test func showsNothingMoreWhenTheFetchIsCancelled() async {
        let screen = makeScreen { _ in throw CancellationError() }
        await screen.load()
        #expect(screen.loadError == nil)
        #expect(screen.displayedText == EmailTouchMessageViewController.text(for: summary()))
    }

    @Test func clearsTheFailureOnceTheMessageLoads() async {
        var full = summary()
        full.bodyText = "Hello there."
        let loaded = full
        let screen = makeScreen { _ in try JSONEncoder().encode(MailResponse.message(loaded)) }
        await screen.load()
        #expect(screen.loadError == nil)
        #expect(screen.displayedText.hasSuffix("\n\nHello there."))
    }

    @Test func putsTheFailureFirstInTheText() {
        let text = EmailTouchMessageViewController.text(for: summary(), loadError: "Timed out.")
        #expect(text.hasPrefix("Could not load the full message: Timed out.\n\nFrom: ann@example.com\n"))
    }
}
