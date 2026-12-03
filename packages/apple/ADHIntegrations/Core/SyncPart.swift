/// The sync part of an integration: where its sync runs.
public enum SyncPart: String {
    case backend
    case device
}

extension SyncPart: Sendable, Hashable, Codable {}
