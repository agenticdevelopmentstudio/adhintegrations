import Foundation
@testable import ADHIntegrationsGmail

/// An in-memory `GmailAPI`. State is lock-protected so it is `Sendable`; tests configure it
/// through the properties and read what was called through the recorded ones.
final class FakeGmailAPI: GmailAPI, @unchecked Sendable {
    struct BatchModifyCall: Equatable {
        var ids: [String]
        var add: [String]
        var remove: [String]
    }

    struct ListCall: Equatable {
        var query: String
        var includeSpamTrash: Bool
    }

    struct SearchCall: Equatable {
        var query: String
        var labelIds: [String]
        var maxResults: Int
        var pageToken: String?
    }

    private let lock = NSLock()
    private var state = State()

    private struct State {
        var emailAddress = "me@example.com"
        var historyId = "100"
        var messages: [String: GmailMessageDTO] = [:]
        var labels: [GmailLabelDTO] = []
        var listPages: [[String]]?
        var historyPages: [GmailHistoryPage] = []
        var historyError: (any Error)?
        var profileError: (any Error)?
        var labelsError: (any Error)?
        var listMessageIdsError: (any Error)?
        var messageErrors: [String: any Error] = [:]
        var batchModifyError: (any Error)?
        var batchModifyErrorsByCall: [Int: any Error] = [:]
        var listGate: (@Sendable () async -> Void)?
        var messageGate: (@Sendable (String) async -> Void)?
        var onListMessageIds: (@Sendable (FakeGmailAPI) -> Void)?
        var listCalls: [ListCall] = []
        var searchPages: [[String]] = []
        var searchError: (any Error)?
        var searchCalls: [SearchCall] = []
        var threadCalls: [String] = []
        var historyCalls: [String] = []
        var batchModifyCalls: [BatchModifyCall] = []
        var profileCalls = 0
        var labelsCalls = 0
        var messageCalls: [String] = []
    }

    private func with<T>(_ body: (inout State) -> T) -> T {
        lock.lock()
        defer { lock.unlock() }
        return body(&state)
    }

    // MARK: Configuration

    var emailAddress: String {
        get { with { $0.emailAddress } }
        set { with { $0.emailAddress = newValue } }
    }
    var historyId: String {
        get { with { $0.historyId } }
        set { with { $0.historyId = newValue } }
    }
    var messages: [String: GmailMessageDTO] {
        get { with { $0.messages } }
        set { with { $0.messages = newValue } }
    }
    var labels: [GmailLabelDTO] {
        get { with { $0.labels } }
        set { with { $0.labels = newValue } }
    }
    /// Pages `listMessageIds` returns; `nil` means one page with every message id, sorted.
    var listPages: [[String]]? {
        get { with { $0.listPages } }
        set { with { $0.listPages = newValue } }
    }
    var historyPages: [GmailHistoryPage] {
        get { with { $0.historyPages } }
        set { with { $0.historyPages = newValue } }
    }
    /// Thrown by `history` when set (for example `GmailCursorExpired()`); cleared with `nil`.
    var historyError: (any Error)? {
        get { with { $0.historyError } }
        set { with { $0.historyError = newValue } }
    }
    /// Thrown by `profile` when set; cleared with `nil`.
    var profileError: (any Error)? {
        get { with { $0.profileError } }
        set { with { $0.profileError = newValue } }
    }
    /// Thrown by `labels` when set; cleared with `nil`.
    var labelsError: (any Error)? {
        get { with { $0.labelsError } }
        set { with { $0.labelsError = newValue } }
    }
    /// Thrown by `listMessageIds` when set; cleared with `nil`.
    var listMessageIdsError: (any Error)? {
        get { with { $0.listMessageIdsError } }
        set { with { $0.listMessageIdsError = newValue } }
    }
    var messageErrors: [String: any Error] {
        get { with { $0.messageErrors } }
        set { with { $0.messageErrors = newValue } }
    }
    var batchModifyError: (any Error)? {
        get { with { $0.batchModifyError } }
        set { with { $0.batchModifyError = newValue } }
    }
    /// Thrown by the `batchModify` call with that 0-based index; earlier calls still apply.
    var batchModifyErrorsByCall: [Int: any Error] {
        get { with { $0.batchModifyErrorsByCall } }
        set { with { $0.batchModifyErrorsByCall = newValue } }
    }
    /// Awaited by every `listMessageIds` before it answers, so a test can hold a sync mid-flight.
    var listGate: (@Sendable () async -> Void)? {
        get { with { $0.listGate } }
        set { with { $0.listGate = newValue } }
    }
    /// Awaited by every `message(id:)` before it answers.
    var messageGate: (@Sendable (String) async -> Void)? {
        get { with { $0.messageGate } }
        set { with { $0.messageGate = newValue } }
    }
    /// Runs on every `listMessageIds`, outside the lock, so it may mutate the fake.
    var onListMessageIds: (@Sendable (FakeGmailAPI) -> Void)? {
        get { with { $0.onListMessageIds } }
        set { with { $0.onListMessageIds = newValue } }
    }

    /// Pages `searchMessageIds` returns, whatever the query; page tokens are "p1", "p2", ….
    var searchPages: [[String]] {
        get { with { $0.searchPages } }
        set { with { $0.searchPages = newValue } }
    }
    /// Thrown by `searchMessageIds` when set.
    var searchError: (any Error)? {
        get { with { $0.searchError } }
        set { with { $0.searchError = newValue } }
    }

    // MARK: Recorded calls

    var searchCalls: [SearchCall] { with { $0.searchCalls } }
    /// Ids passed to `thread`, in call order.
    var threadCalls: [String] { with { $0.threadCalls } }

    var listCalls: [ListCall] { with { $0.listCalls } }
    var historyCalls: [String] { with { $0.historyCalls } }
    var batchModifyCalls: [BatchModifyCall] { with { $0.batchModifyCalls } }
    var profileCalls: Int { with { $0.profileCalls } }
    var labelsCalls: Int { with { $0.labelsCalls } }
    /// Ids passed to `message`, in call order.
    var messageCalls: [String] { with { $0.messageCalls } }

    func setMessage(_ message: GmailMessageDTO) {
        with { $0.messages[message.id] = message }
    }

    // MARK: GmailAPI

    func profile() async throws -> GmailProfile {
        let (profile, error) = with { state -> (GmailProfile, (any Error)?) in
            state.profileCalls += 1
            return (GmailProfile(emailAddress: state.emailAddress, historyId: state.historyId), state.profileError)
        }
        if let error { throw error }
        return profile
    }

    func listMessageIds(query: String, includeSpamTrash: Bool, pageToken: String?) async throws -> GmailIdPage {
        let (hook, error) = with { state -> ((@Sendable (FakeGmailAPI) -> Void)?, (any Error)?) in
            state.listCalls.append(ListCall(query: query, includeSpamTrash: includeSpamTrash))
            return (state.onListMessageIds, state.listMessageIdsError)
        }
        if let error { throw error }
        hook?(self)
        if let gate = with({ $0.listGate }) { await gate() }
        let pages = with { $0.listPages ?? [$0.messages.keys.sorted()] }
        let index = pageToken.flatMap(Int.init) ?? 0
        guard index < pages.count else { return GmailIdPage(ids: [], nextPageToken: nil) }
        return GmailIdPage(ids: pages[index], nextPageToken: index + 1 < pages.count ? String(index + 1) : nil)
    }

    func searchMessageIds(
        query: String, labelIds: [String], maxResults: Int, pageToken: String?
    ) async throws -> GmailIdPage {
        let (pages, error) = with { state -> ([[String]], (any Error)?) in
            state.searchCalls.append(
                SearchCall(query: query, labelIds: labelIds, maxResults: maxResults, pageToken: pageToken))
            return (state.searchPages, state.searchError)
        }
        if let error { throw error }
        let index = pageToken.flatMap { Int($0.dropFirst()) } ?? 0
        guard index < pages.count else { return GmailIdPage(ids: [], nextPageToken: nil) }
        return GmailIdPage(ids: pages[index], nextPageToken: index + 1 < pages.count ? "p\(index + 1)" : nil)
    }

    /// Every stored message with that thread id, by `internalDate`; 404 when there are none.
    func thread(id: String) async throws -> GmailThreadDTO {
        let messages = with { state -> [GmailMessageDTO] in
            state.threadCalls.append(id)
            return state.messages.values.filter { $0.threadId == id }
                .sorted { Int($0.internalDate ?? "") ?? 0 < Int($1.internalDate ?? "") ?? 0 }
        }
        guard !messages.isEmpty else { throw IntegrationError.gmail(status: 404, message: "Not Found") }
        return GmailThreadDTO(id: id, messages: messages)
    }

    func message(id: String) async throws -> GmailMessageDTO {
        if let gate = with({ $0.messageGate }) { await gate(id) }
        let (message, error) = with { state -> (GmailMessageDTO?, (any Error)?) in
            state.messageCalls.append(id)
            return (state.messages[id], state.messageErrors[id])
        }
        if let error { throw error }
        guard let message else { throw IntegrationError.gmail(status: 404, message: "Not Found") }
        return message
    }

    func history(startHistoryId: String, pageToken: String?) async throws -> GmailHistoryPage {
        let (pages, error) = with { state -> ([GmailHistoryPage], (any Error)?) in
            state.historyCalls.append(startHistoryId)
            return (state.historyPages, state.historyError)
        }
        if let error { throw error }
        let index = pageToken.flatMap(Int.init) ?? 0
        guard index < pages.count else {
            return GmailHistoryPage(changedIds: [], deletedIds: [], historyId: startHistoryId, nextPageToken: nil)
        }
        let page = pages[index]
        return GmailHistoryPage(
            changedIds: page.changedIds, deletedIds: page.deletedIds, historyId: page.historyId,
            nextPageToken: index + 1 < pages.count ? String(index + 1) : nil)
    }

    func labels() async throws -> [GmailLabelDTO] {
        let (labels, error) = with { state -> ([GmailLabelDTO], (any Error)?) in
            state.labelsCalls += 1
            return (state.labels, state.labelsError)
        }
        if let error { throw error }
        return labels
    }

    /// Records the call; unless `batchModifyError` is set, applies the label change to the stored
    /// messages the way Gmail would.
    func batchModify(ids: [String], add: [String], remove: [String]) async throws {
        let error = with { state -> (any Error)? in
            let index = state.batchModifyCalls.count
            state.batchModifyCalls.append(BatchModifyCall(ids: ids, add: add, remove: remove))
            if let error = state.batchModifyError ?? state.batchModifyErrorsByCall[index] { return error }
            for id in ids {
                guard let old = state.messages[id] else { continue }
                var labelIds = (old.labelIds ?? []).filter { !remove.contains($0) }
                for label in add where !labelIds.contains(label) { labelIds.append(label) }
                state.messages[id] = GmailMessageDTO(
                    id: old.id, threadId: old.threadId, labelIds: labelIds, snippet: old.snippet,
                    historyId: old.historyId, internalDate: old.internalDate, payload: old.payload)
            }
            return nil
        }
        if let error { throw error }
    }
}
