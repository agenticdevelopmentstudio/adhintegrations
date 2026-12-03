import ADHIntegrationsMail
import Foundation
import Testing

/// Overlapping reloads of a list screen: only the latest one writes what the screen shows.
@MainActor
struct EmailTouchListReloadTests {
    @Test func anOlderLoadFinishingLastDoesNotOverwriteANewerOne() async {
        let screen = GatedListScreen()
        let first = Task { await screen.reload() }
        await screen.waitForFetches(1)
        let second = Task { await screen.reload() }
        await screen.waitForFetches(2)

        screen.answer(1, with: ["new"])
        await second.value
        screen.answer(0, with: ["old"])
        await first.value

        #expect(screen.state.rows == ["new"])
    }

    @Test func anOlderLoadFailingLastDoesNotReplaceANewerOne() async {
        let screen = GatedListScreen()
        let first = Task { await screen.reload() }
        await screen.waitForFetches(1)
        let second = Task { await screen.reload() }
        await screen.waitForFetches(2)

        screen.answer(1, with: ["new"])
        await second.value
        screen.fail(0, with: MailClientError.remote("The hub is offline."))
        await first.value

        #expect(screen.state.rows == ["new"])
        #expect(screen.placeholderText == nil)
    }

    @Test func aCancelledLoadLeavesTheScreenLoading() async {
        let screen = GatedListScreen()
        let load = Task { await screen.reload() }
        await screen.waitForFetches(1)

        screen.fail(0, with: CancellationError())
        await load.value

        #expect(screen.placeholderText == "Loading…")
    }
}
