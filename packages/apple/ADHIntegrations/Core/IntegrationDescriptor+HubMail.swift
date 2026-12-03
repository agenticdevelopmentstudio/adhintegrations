extension IntegrationDescriptor {
    /// Gmail through the hub: the hub's Gmail OAuth connection, synced by the
    /// backend; no UI and no model access of its own.
    public static let hubMail = IntegrationDescriptor(
        provider: "gmail",
        connection: ConnectionPart(authMethods: [.oauth]),
        sync: .backend,
        operationalUI: false,
        configurationUI: false,
        modelAccess: nil
    )
}
