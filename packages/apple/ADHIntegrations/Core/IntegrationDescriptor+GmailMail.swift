extension IntegrationDescriptor {
    /// Gmail on the device: on-device Google OAuth (`GoogleAuthorizer`), device
    /// sync (`GmailSyncWorker`), the mail browser, Gmail settings, and the mail
    /// MCP tools in adhsdk's `MailToolSource` order.
    public static let gmailMail = IntegrationDescriptor(
        provider: "gmail",
        connection: ConnectionPart(authMethods: [.oauth]),
        sync: .device,
        operationalUI: true,
        configurationUI: true,
        modelAccess: ModelAccessPart(mcpTools: [
            "mail_list_accounts",
            "mail_list_labels",
            "mail_list_messages",
            "mail_get_message",
            "mail_get_thread",
            "mail_modify_labels",
            "mail_move_messages",
        ])
    )
}
