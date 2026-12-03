/// The model-access part of an integration: how models reach its data.
public struct ModelAccessPart {
    /// MCP tool names, in the order the tool source registers them.
    public let mcpTools: [String]

    public init(mcpTools: [String]) {
        self.mcpTools = mcpTools
    }
}

extension ModelAccessPart: Sendable, Hashable {}
