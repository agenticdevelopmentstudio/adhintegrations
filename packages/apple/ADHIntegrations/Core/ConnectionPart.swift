/// The connection part of an integration: how it authenticates.
public struct ConnectionPart {
    public let authMethods: [AuthMethod]

    public init(authMethods: [AuthMethod]) {
        self.authMethods = authMethods
    }
}

extension ConnectionPart: Sendable, Hashable {}
