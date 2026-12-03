import Foundation
import ADHIntegrationsCore

/// Test helper: the checked-in `catalog/providers.json`, bundled into the test
/// target as a resource. A class only so `Bundle(for:)` can find that bundle.
final class ProviderCatalog {
    let providerIds: [String]
    let authMethods: [String]

    init(providerIds: [String], authMethods: [String]) {
        self.providerIds = providerIds
        self.authMethods = authMethods
    }
}

extension ProviderCatalog: Sendable {}

extension ProviderCatalog {
    enum LoadError: Error {
        case missingResource
    }

    struct File: Decodable {
        let authMethods: [String]
        let providers: [Entry]
    }

    struct Entry: Decodable {
        let id: String
        let authMethod: String
    }

    static func load() throws -> ProviderCatalog {
        guard let url = Bundle(for: ProviderCatalog.self).url(forResource: "providers", withExtension: "json") else {
            throw LoadError.missingResource
        }
        let file = try JSONDecoder().decode(File.self, from: Data(contentsOf: url))
        return ProviderCatalog(providerIds: file.providers.map(\.id), authMethods: file.authMethods)
    }

    /// The providers of `descriptors` that the catalog does not list, each once,
    /// in the order first seen (as TypeScript's `missingProviders` reports them).
    static func missingProviders(in descriptors: [IntegrationDescriptor]) throws -> [String] {
        let known = Set(try load().providerIds)
        var missing: [String] = []
        for descriptor in descriptors where !known.contains(descriptor.provider) && !missing.contains(descriptor.provider) {
            missing.append(descriptor.provider)
        }
        return missing
    }
}
