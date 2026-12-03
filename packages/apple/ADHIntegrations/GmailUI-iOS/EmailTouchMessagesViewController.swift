#if os(iOS)
import ADHIntegrationsMail
import UIKit

/// One account's messages, newest first as the client returns them. Picking one shows it.
@MainActor
public final class EmailTouchMessagesViewController: EmailTouchListViewController<MailMessage> {
    private let client: MailClient
    public let account: String

    public init(client: MailClient, account: String, title: String) {
        self.client = client
        self.account = account
        super.init(emptyText: "No messages.")
        self.title = title
    }

    override public func viewDidLoad() {
        super.viewDidLoad()
        tableView.accessibilityIdentifier = "email.messages"
    }

    override public func fetch() async throws -> [MailMessage] {
        try await client.messages(MailMessageFilter(account: account)).messages
    }

    override public func tableView(_ tableView: UITableView, cellForRowAt indexPath: IndexPath) -> UITableViewCell {
        let message = state.rows[indexPath.row]
        let cell = UITableViewCell(style: .subtitle, reuseIdentifier: nil)
        var content = cell.defaultContentConfiguration()
        content.text = message.subject.isEmpty ? "(no subject)" : message.subject
        content.secondaryText = "\(message.from) — \(message.snippet)"
        content.secondaryTextProperties.numberOfLines = 2
        cell.contentConfiguration = content
        cell.accessoryType = .disclosureIndicator
        return cell
    }

    override public func tableView(_ tableView: UITableView, didSelectRowAt indexPath: IndexPath) {
        tableView.deselectRow(at: indexPath, animated: true)
        let message = state.rows[indexPath.row]
        navigationController?.pushViewController(
            EmailTouchMessageViewController(client: client, account: account, summary: message),
            animated: true
        )
    }
}
#endif
