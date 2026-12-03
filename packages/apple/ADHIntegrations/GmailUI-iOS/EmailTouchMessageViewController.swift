import ADHIntegrationsMail
import UIKit

/// One message: its headers, then its body as text, fetched in full when it opens.
@MainActor
public final class EmailTouchMessageViewController: UIViewController {
    private let client: MailClient
    private let account: String
    public private(set) var message: MailMessage
    /// Why the full message could not be fetched, or nil when it was (or has not been tried).
    public private(set) var loadError: String?
    private let textView = UITextView()
    private var loadTask: Task<Void, Never>?

    public init(client: MailClient, account: String, summary: MailMessage) {
        self.client = client
        self.account = account
        self.message = summary
        super.init(nibName: nil, bundle: nil)
        title = summary.subject.isEmpty ? "(no subject)" : summary.subject
    }

    @available(*, unavailable)
    public required init?(coder: NSCoder) {
        fatalError("init(coder:) is not supported")
    }

    override public func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .systemBackground
        textView.isEditable = false
        textView.font = .preferredFont(forTextStyle: .body)
        textView.adjustsFontForContentSizeCategory = true
        textView.dataDetectorTypes = [.link]
        textView.accessibilityIdentifier = "email.message"
        textView.frame = view.bounds
        textView.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        view.addSubview(textView)
        render()
        loadTask = Task { [weak self] in await self?.load() }
    }

    /// Fetches the full message. A failure is shown above the headers; a cancelled fetch
    /// changes nothing.
    public func load() async {
        do {
            message = try await client.message(account: account, id: message.id)
            loadError = nil
        } catch is CancellationError {
            return
        } catch {
            loadError = error.localizedDescription
        }
        render()
    }

    /// What the screen shows: the message's text, headed by the load failure when there is one.
    public var displayedText: String {
        Self.text(for: message, loadError: loadError)
    }

    /// The message as text: From, To, Cc (when present), the date, then the body. A message
    /// with only an HTML body shows its snippet until a text body arrives. A `loadError` comes
    /// first, so a reader seeing only the snippet knows the full message failed to load.
    public static func text(for message: MailMessage, loadError: String? = nil) -> String {
        var lines: [String] = []
        if let loadError {
            lines.append("Could not load the full message: \(loadError)")
            lines.append("")
        }
        lines.append("From: \(message.from)")
        if !message.to.isEmpty { lines.append("To: \(message.to.joined(separator: ", "))") }
        if !message.cc.isEmpty { lines.append("Cc: \(message.cc.joined(separator: ", "))") }
        lines.append("Date: \(message.date)")
        lines.append("")
        lines.append(message.bodyText ?? message.snippet)
        return lines.joined(separator: "\n")
    }

    private func render() {
        guard isViewLoaded else { return }
        textView.text = displayedText
    }

    deinit {
        loadTask?.cancel()
    }
}
