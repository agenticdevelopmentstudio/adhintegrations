#if os(iOS)
import UIKit

/// A plain list screen for the Email App: one section of rows, a refresh control, and a
/// placeholder line while it loads, when it is empty, or when loading failed.
@MainActor
open class EmailTouchListViewController<Row: Sendable>: UITableViewController {
    public private(set) var state: EmailTouchLoadState<Row> = .loading
    public let emptyText: String
    private var loadTask: Task<Void, Never>?

    public init(emptyText: String) {
        self.emptyText = emptyText
        super.init(style: .plain)
    }

    @available(*, unavailable)
    public required init?(coder: NSCoder) {
        fatalError("init(coder:) is not supported")
    }

    override open func viewDidLoad() {
        super.viewDidLoad()
        refreshControl = UIRefreshControl()
        refreshControl?.addAction(UIAction { [weak self] _ in
            guard let self else { return }
            Task { await self.reload() }
        }, for: .valueChanged)
        loadTask = Task { await reload() }
    }

    /// Fetches the rows; a subclass supplies them.
    open func fetch() async throws -> [Row] { [] }

    /// Loads (or reloads) the rows and redraws.
    public func reload() async {
        do {
            state = .loaded(try await fetch())
        } catch is CancellationError {
            return
        } catch {
            state = .failed(error.localizedDescription)
        }
        refreshControl?.endRefreshing()
        tableView.reloadData()
        updatePlaceholder()
    }

    /// The text shown in place of rows, or nil when there are rows.
    public var placeholderText: String? {
        switch state {
        case .loading: "Loading…"
        case let .failed(message): message
        case let .loaded(rows): rows.isEmpty ? emptyText : nil
        }
    }

    private func updatePlaceholder() {
        guard let text = placeholderText else {
            tableView.backgroundView = nil
            return
        }
        let label = UILabel()
        label.text = text
        label.textColor = .secondaryLabel
        label.textAlignment = .center
        label.numberOfLines = 0
        tableView.backgroundView = label
    }

    override open func numberOfSections(in tableView: UITableView) -> Int { 1 }

    override open func tableView(_ tableView: UITableView, numberOfRowsInSection section: Int) -> Int {
        state.rows.count
    }

    deinit {
        loadTask?.cancel()
    }
}
#endif
