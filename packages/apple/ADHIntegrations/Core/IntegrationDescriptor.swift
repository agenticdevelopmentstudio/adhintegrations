/// One integration: its catalog provider and which of the five parts it has.
public struct IntegrationDescriptor {
    public let provider: String
    public let connection: ConnectionPart?
    public let sync: SyncPart?
    public let operationalUI: Bool
    public let configurationUI: Bool
    public let modelAccess: ModelAccessPart?

    public init(
        provider: String,
        connection: ConnectionPart? = nil,
        sync: SyncPart? = nil,
        operationalUI: Bool = false,
        configurationUI: Bool = false,
        modelAccess: ModelAccessPart? = nil
    ) {
        self.provider = provider
        self.connection = connection
        self.sync = sync
        self.operationalUI = operationalUI
        self.configurationUI = configurationUI
        self.modelAccess = modelAccess
    }
}

extension IntegrationDescriptor: Sendable, Hashable {}
