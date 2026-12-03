import ADHIntegrationsGmailUI

/// A list screen whose fetches wait until the test answers them, in any order.
@MainActor
final class GatedListScreen: EmailTouchListViewController<String> {
    private var pending: [CheckedContinuation<[String], Error>] = []

    init() {
        super.init(emptyText: "Nothing here.")
    }

    override func fetch() async throws -> [String] {
        try await withCheckedThrowingContinuation { pending.append($0) }
    }

    /// Waits until `count` fetches have started.
    func waitForFetches(_ count: Int) async {
        while pending.count < count { await Task.yield() }
    }

    /// Ends fetch `index` (counted from zero) with `rows`.
    func answer(_ index: Int, with rows: [String]) {
        pending[index].resume(returning: rows)
    }

    /// Ends fetch `index` (counted from zero) by throwing `error`.
    func fail(_ index: Int, with error: any Error) {
        pending[index].resume(throwing: error)
    }
}
