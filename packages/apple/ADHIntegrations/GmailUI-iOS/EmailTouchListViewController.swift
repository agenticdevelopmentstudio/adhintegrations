import UIKit

/// A plain list screen for the Email App: one section of rows, a refresh control, and a
/// placeholder line while it loads, when it is empty, or when loading failed.
@MainActor
open class EmailTouchListViewController<Row: Sendable>: UITableViewController {
    public private(set) var state: EmailTouchLoadState<Row> = .loading
    public let emptyText: String
    private var loadTask: Task<Void, Never>?
    /// Counts the loads started; only the newest one may write `state`.
    private var loadGeneration = 0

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
            self?.startLoading()
        }, for: .valueChanged)
        updatePlaceholder()
        startLoading()
    }

    /// Cancels any load still running and starts a new one, so only the latest load writes.
    private func startLoading() {
        loadTask?.cancel()
        loadTask = Task { [weak self] in await self?.reload() }
    }

    /// Fetches the rows; a subclass supplies them.
    open func fetch() async throws -> [Row] { [] }

    /// Loads (or reloads) the rows and redraws. A load that a newer one has superseded, or that
    /// was cancelled, leaves `state` alone; the latest load always ends the refresh spinner.
    public func reload() async {
        loadGeneration += 1
        let generation = loadGeneration
        defer {
            if generation == loadGeneration { redraw() }
        }
        let result: EmailTouchLoadState<Row>
        do {
            result = .loaded(try await fetch())
        } catch is CancellationError {
            return
        } catch {
            result = .failed(error.localizedDescription)
        }
        guard generation == loadGeneration, !Task.isCancelled else { return }
        state = result
    }

    private func redraw() {
        guard isViewLoaded else { return }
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
