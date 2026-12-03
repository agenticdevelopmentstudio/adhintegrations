import ADHIntegrationsGmailUI
import ADHIntegrationsMail
import Foundation
import Testing

/// The message screen's text: the headers it shows, then the body or the snippet.
@MainActor
struct EmailTouchMessageTextTests {
    private func message(cc: [String] = [], bodyText: String? = "Hello there.") -> MailMessage {
        MailMessage(
            id: "m1", gmailId: "g1", threadId: "t1", account: "a1", from: "ann@example.com",
            to: ["bob@example.com", "cy@example.com"], cc: cc, labels: [], labelNames: [],
            subject: "Lunch", snippet: "Hello…", date: "2026-12-03T12:00:00Z", mailClass: .filed,
            bodyText: bodyText, bodyHtml: nil, attachments: []
        )
    }

    @Test func showsTheHeadersThenTheBody() {
        let text = EmailTouchMessageViewController.text(for: message())
        #expect(text == """
            From: ann@example.com
            To: bob@example.com, cy@example.com
            Date: 2026-12-03T12:00:00Z

            Hello there.
            """)
    }

    @Test func showsCcOnlyWhenThereIsOne() {
        let text = EmailTouchMessageViewController.text(for: message(cc: ["dee@example.com"]))
        #expect(text.contains("\nCc: dee@example.com\n"))
        #expect(!EmailTouchMessageViewController.text(for: message()).contains("Cc:"))
    }

    @Test func fallsBackToTheSnippetWithoutATextBody() {
        let text = EmailTouchMessageViewController.text(for: message(bodyText: nil))
        #expect(text.hasSuffix("\n\nHello…"))
    }
}
