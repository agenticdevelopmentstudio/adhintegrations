import Testing
import ADHIntegrationsCore

@Suite struct ProviderCatalogTests {
    @Test func everyDescriptorProviderIsInTheCatalog() throws {
        #expect(try ProviderCatalog.missingProviders(in: IntegrationDescriptor.all) == [])
    }

    @Test func authMethodsMatchTheCatalogUnionPlusDevice() throws {
        let catalog = try ProviderCatalog.load()
        let swiftMethods = AuthMethod.allCases.filter { $0 != .device }.map(\.rawValue)
        #expect(swiftMethods == catalog.authMethods)
        #expect(AuthMethod.allCases.last == .device)
    }

    @Test func aMisspelledProviderIsReportedByName() throws {
        #expect(try ProviderCatalog.missingProviders(in: [IntegrationDescriptor(provider: "gmial")]) == ["gmial"])
    }

    @Test func eachMissingProviderIsReportedOnceInFirstSeenOrder() throws {
        let descriptors = [
            IntegrationDescriptor(provider: "b"),
            IntegrationDescriptor(provider: "gmail"),
            IntegrationDescriptor(provider: "a"),
            IntegrationDescriptor(provider: "b"),
        ]
        #expect(try ProviderCatalog.missingProviders(in: descriptors) == ["b", "a"])
    }

    @Test func catalogListsGmail() throws {
        #expect(try ProviderCatalog.load().providerIds.contains("gmail"))
    }
}
