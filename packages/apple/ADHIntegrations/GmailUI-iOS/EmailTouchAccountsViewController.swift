#if os(iOS)
import ADHIntegrationsMail
import UIKit

/// The Email App's first screen on iOS: the connected accounts. Picking one shows its mail.
@MainActor
public final class EmailTouchAccountsViewController: EmailTouchListViewController<MailAccount> {
    private let client: MailClient

    public init(client: MailClient) {
        self.client = client
        super.init(emptyText: "No mail accounts are connected. Connect one in the hub.")
        title = "Email"
    }

    override public func viewDidLoad() {
        super.viewDidLoad()
        tableView.accessibilityIdentifier = "email.accounts"
    }

    override public func fetch() async throws -> [MailAccount] {
        try await client.accounts()
    }

    override public func tableView(_ tableView: UITableView, cellForRowAt indexPath: IndexPath) -> UITableViewCell {
        let account = state.rows[indexPath.row]
        let cell = UITableViewCell(style: .subtitle, reuseIdentifier: nil)
        var content = cell.defaultContentConfiguration()
        content.text = account.email
        content.secondaryText = account.lastError ?? account.status.rawValue.capitalized
        content.secondaryTextProperties.color = account.lastError == nil ? .secondaryLabel : .systemRed
        cell.contentConfiguration = content
        cell.accessoryType = .disclosureIndicator
        return cell
    }

    override public func tableView(_ tableView: UITableView, didSelectRowAt indexPath: IndexPath) {
        tableView.deselectRow(at: indexPath, animated: true)
        let account = state.rows[indexPath.row]
        navigationController?.pushViewController(
            EmailTouchMessagesViewController(client: client, account: account.id, title: account.email),
            animated: true
        )
    }
}
#endif
