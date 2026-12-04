import Foundation
import MachO
import os

/// adhsdk has dropped its own copy of this module, `AgenticDeveloperHubSDKIntegrations`, but
/// apps still pinned to an older adhsdk (Temporal, until it cuts over) link it through
/// `AgenticDeveloperHubSDKMacOS`. A process
/// that loads both copies has two `GmailQuotaPacer.shared`s, two sync schedulers and two
/// writers of the same `integrations.gmail.*` Keychain items, and two syncing copies would
/// together exceed Google's per-user quota that each pacer only keeps on its own.
///
/// So in a process where adhsdk's copy is loaded, this copy stands down: adhsdk's code keeps
/// working as it did, and this copy refuses to start its scheduler or send any Gmail request,
/// logging a fault and throwing `Refused`. Delete this type and its two call sites
/// (`MailIntegrationService.start`, `GmailRESTClient.makeRequest`) once no app pins an adhsdk
/// that still ships the old copy.
enum AdhsdkIntegrationsCopy {
    /// The path fragment of adhsdk's framework in a loaded image's path.
    static let imageMarker = "/AgenticDeveloperHubSDKIntegrations.framework/"

    /// Whether adhsdk's copy is loaded. Read once: it is linked at launch, never unloaded.
    static let isLoaded: Bool = isLoaded(in: loadedImagePaths())

    private static let logger = Logger(subsystem: "com.agenticdeveloperhub.integrations", category: "Mail")

    /// Thrown by everything this copy refuses while adhsdk's copy is loaded.
    struct Refused: LocalizedError {
        let operation: String
        var errorDescription: String? {
            "ADHIntegrationsGmail refuses to \(operation): adhsdk's AgenticDeveloperHubSDKIntegrations "
                + "is loaded in this process, and two copies syncing would exceed Gmail's per-user quota. "
                + "This app pins an adhsdk that still ships that copy; use it until the app moves past it."
        }
    }

    static func isLoaded(in imagePaths: [String]) -> Bool {
        imagePaths.contains { $0.contains(imageMarker) }
    }

    /// Throws `Refused`, after logging a fault, when adhsdk's copy is loaded.
    static func refuseIfLoaded(_ operation: String) throws {
        guard isLoaded else { return }
        let refusal = Refused(operation: operation)
        logger.fault("\(refusal.errorDescription ?? "", privacy: .public)")
        throw refusal
    }

    private static func loadedImagePaths() -> [String] {
        (0..<_dyld_image_count()).compactMap { index in
            _dyld_get_image_name(index).map { String(cString: $0) }
        }
    }
}
