
`AuthMethod` names how an integration's connection authenticates. It is a closed set of seven identifiers: the six that adhbackend's `AuthMethod` union declares (`src/adh/src/integration/types.ts`, recorded in `catalog/providers.json` under `authMethods`), in that union's order, followed by `device`, which this repo adds for integrations that need no hub credential.

It is shared contract code with no behavior beyond naming. It holds no credential, token or secret; it only says which kind of credential flow a connection uses. The descriptor types ([IntegrationDescriptor](cookbook:ff90e37c-5ee1-491a-ba3f-60523ecc3dde) and the [v1 descriptors](cookbook:913155f7-486b-4be6-bbc8-38fede2ed3ce)) use it as the element type of their connection part's list of auth methods (`ConnectionPart.authMethods` in Swift, `IntegrationDescriptor.connection.authMethods` in TypeScript).

The Swift source is the `AuthMethod` enum with `String` raw values, conforming to `Sendable`, `Hashable`, `Codable` and `CaseIterable`. The TypeScript source is the `AUTH_METHODS` readonly tuple and the `AuthMethod` type derived from it.

