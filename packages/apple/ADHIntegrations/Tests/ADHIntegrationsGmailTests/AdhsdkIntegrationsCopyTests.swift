import Testing
import Foundation
@testable import ADHIntegrationsGmail

@Suite("AdhsdkIntegrationsCopy")
struct AdhsdkIntegrationsCopyTests {

    @Test("an image inside adhsdk's integrations framework means its copy is loaded")
    func loadedWhenFrameworkImagePresent() {
        let paths = [
            "/usr/lib/libSystem.B.dylib",
            "/Applications/Hub.app/Contents/Frameworks/AgenticDeveloperHubSDKIntegrations.framework/Versions/A/AgenticDeveloperHubSDKIntegrations",
            "/Applications/Hub.app/Contents/Frameworks/ADHIntegrationsGmail.framework/Versions/A/ADHIntegrationsGmail",
        ]
        #expect(AdhsdkIntegrationsCopy.isLoaded(in: paths))
    }

    @Test("no image inside adhsdk's integrations framework means its copy is not loaded")
    func notLoadedWithoutFrameworkImage() {
        let paths = [
            "/usr/lib/libSystem.B.dylib",
            "/Applications/Hub.app/Contents/Frameworks/AgenticDeveloperHubSDKMacOS.framework/Versions/A/AgenticDeveloperHubSDKMacOS",
            "/Applications/Hub.app/Contents/Frameworks/ADHIntegrationsGmail.framework/Versions/A/ADHIntegrationsGmail",
        ]
        #expect(!AdhsdkIntegrationsCopy.isLoaded(in: paths))
        #expect(!AdhsdkIntegrationsCopy.isLoaded(in: []))
    }

    @Test(
        "near-miss names are not adhsdk's integrations framework",
        arguments: [
            "/Frameworks/AgenticDeveloperHubSDKIntegrationsX.framework/AgenticDeveloperHubSDKIntegrationsX",
            "/Frameworks/XAgenticDeveloperHubSDKIntegrations.framework/XAgenticDeveloperHubSDKIntegrations",
            "/Frameworks/AgenticDeveloperHubSDKIntegration.framework/AgenticDeveloperHubSDKIntegration",
            "/Frameworks/agenticdeveloperhubsdkintegrations.framework/agenticdeveloperhubsdkintegrations",
            "/Frameworks/AgenticDeveloperHubSDKIntegrations.frameworks/AgenticDeveloperHubSDKIntegrations",
            "/Frameworks/AgenticDeveloperHubSDKIntegrations.framework",
            "/usr/lib/AgenticDeveloperHubSDKIntegrations.dylib",
        ]
    )
    func nearMissNotLoaded(path: String) {
        #expect(!AdhsdkIntegrationsCopy.isLoaded(in: [path]))
    }
}
