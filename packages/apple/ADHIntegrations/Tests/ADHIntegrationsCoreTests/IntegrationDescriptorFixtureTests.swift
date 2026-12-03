import Testing
import ADHIntegrationsCore

/// The integration-descriptor recipe's Apple fixtures (integration-descriptor-002 and 003):
/// the type carries what it is given, apart from the built-in descriptors.
@Suite struct IntegrationDescriptorFixtureTests {
    /// integration-descriptor-002
    @Test func everyPartIsKeptAsGiven() {
        let descriptor = IntegrationDescriptor(
            provider: "p",
            connection: ConnectionPart(authMethods: [.oauth]),
            sync: .device,
            operationalUI: true,
            configurationUI: true,
            modelAccess: ModelAccessPart(mcpTools: ["a", "b"])
        )
        #expect(descriptor.provider == "p")
        #expect(descriptor.connection == ConnectionPart(authMethods: [.oauth]))
        #expect(descriptor.sync == .device)
        #expect(descriptor.operationalUI == true)
        #expect(descriptor.configurationUI == true)
        #expect(descriptor.modelAccess?.mcpTools == ["a", "b"])
    }

    /// integration-descriptor-003
    @Test func backendSyncAloneLeavesTheRestOff() {
        let descriptor = IntegrationDescriptor(provider: "p", sync: .backend)
        #expect(descriptor.sync == .backend)
        #expect(descriptor.operationalUI == false)
        #expect(descriptor.configurationUI == false)
        #expect(descriptor.modelAccess == nil)
    }
}
