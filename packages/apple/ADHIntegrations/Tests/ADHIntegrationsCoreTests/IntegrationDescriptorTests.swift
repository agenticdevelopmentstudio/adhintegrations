import Testing
import ADHIntegrationsCore

@Suite struct IntegrationDescriptorTests {
    @Test func gmailMailHasTheDecidedValues() {
        let descriptor = IntegrationDescriptor.gmailMail
        #expect(descriptor.provider == "gmail")
        #expect(descriptor.connection == ConnectionPart(authMethods: [.oauth]))
        #expect(descriptor.sync == .device)
        #expect(descriptor.operationalUI == true)
        #expect(descriptor.configurationUI == true)
        #expect(descriptor.modelAccess == ModelAccessPart(mcpTools: [
            "mail_list_accounts",
            "mail_list_labels",
            "mail_list_messages",
            "mail_get_message",
            "mail_get_thread",
            "mail_modify_labels",
            "mail_move_messages",
        ]))
    }

    @Test func hubMailHasTheDecidedValues() {
        let descriptor = IntegrationDescriptor.hubMail
        #expect(descriptor.provider == "gmail")
        #expect(descriptor.connection == ConnectionPart(authMethods: [.oauth]))
        #expect(descriptor.sync == .backend)
        #expect(descriptor.operationalUI == false)
        #expect(descriptor.configurationUI == false)
        #expect(descriptor.modelAccess == nil)
    }

    @Test func allHoldsBothDescriptorsWithoutDuplicates() {
        let all = IntegrationDescriptor.all
        #expect(all == [.gmailMail, .hubMail])
        #expect(Set(all).count == all.count)
    }

    @Test func initDefaultsLeaveEveryPartOff() {
        let descriptor = IntegrationDescriptor(provider: "x")
        #expect(descriptor.connection == nil)
        #expect(descriptor.sync == nil)
        #expect(descriptor.operationalUI == false)
        #expect(descriptor.configurationUI == false)
        #expect(descriptor.modelAccess == nil)
    }
}
