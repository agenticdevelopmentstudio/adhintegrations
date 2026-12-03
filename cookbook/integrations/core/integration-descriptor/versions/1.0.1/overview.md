
`IntegrationDescriptor` describes one integration: the catalog provider it talks to and which of the five parts it has (connection, sync, operational UI, configuration UI, model access). It is plain data with no behavior beyond construction and equality on Apple. The web implementation adds one pure function, `missingProviders`, that reports descriptor providers absent from a caller-supplied list of catalog ids.

The TypeScript doc comment declares that the interface "Mirrors the Swift `IntegrationDescriptor` in `ADHIntegrationsCore`". The shared contract is the six fields below. The platforms diverge in how the part fields are typed and in the web-only function; both are called out as requirements.

The part types `ConnectionPart`, `SyncPart` and `ModelAccessPart` (and the web inline shapes that correspond to them) are specified here, in this ingredient; they have no ingredients of their own. `AuthMethod` has its own ingredient: [adhintegrations.ingredient.integrations.core.auth-method](cookbook:a9948e27-83f0-4d14-a988-efb6c956f83c). The built-in descriptors (`gmailMail`, `hubMail`) and the `all` list are specified in the [adhintegrations.ingredient.integrations.core.descriptors](cookbook:913155f7-486b-4be6-bbc8-38fede2ed3ce) ingredient.

