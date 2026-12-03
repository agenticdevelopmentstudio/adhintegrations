#if os(iOS)
import Foundation

/// What a mail screen on iOS is showing: loading, the rows, or why it could not load.
public enum EmailTouchLoadState<Row: Sendable>: Sendable {
    case loading
    case loaded([Row])
    case failed(String)

    public var rows: [Row] {
        if case let .loaded(rows) = self { return rows }
        return []
    }
}
#endif
