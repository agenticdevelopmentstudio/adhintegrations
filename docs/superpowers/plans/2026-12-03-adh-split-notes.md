# adh-split — notes

Decisions made while building, and why. Newest phase last.

## Phase 1

- **XcodeGen expands `${ADHSDK_ROOT}` in `projectReferences.path`.** Checked with XcodeGen 2.47.0 on a throwaway pair of specs in the scratchpad: with `OTHER_ROOT=../other` the generated pbxproj held `path = ../other/Other.xcodeproj`; with the variable unset, xcodegen stopped with `Spec validation error: Project reference Other has a project file path that doesn't exist "${OTHER_ROOT}/Other.xcodeproj"`. So the spec's `project.local.yml` fallback is not needed, and a missing variable fails loudly rather than producing a broken project.
- **`ADHSDK_ROOT` is relative to the project directory** (`../../../external/adhsdk` standalone, `../../../../adhsdk` inside a consumer's `external/`), so the generated project names no user's home folder.
- **adhsdk commits its `.xcodeproj` files** (`git ls-files packages/apple | grep pbxproj` lists six, including `AgenticDeveloperHubSDK.xcodeproj`), so the submodule checkout already holds the project `ADHIntegrations` references; `xcgen.py` never has to generate inside the submodule.
- **AuthMethod source:** adhbackend `src/adh/src/integration/types.ts:23-29` (`'oauth' | 'oauth_instance' | 'plaid_link' | 'api_key' | 'app_password' | 'github_app'`). The catalog is `src/adh/src/integration/providers/catalog.ts:75-676` (`PROVIDER_CATALOG`, 27 `providerId` entries; its comment still says 25).
- **Descriptor values.** The Gmail mail tools come from adhsdk `packages/apple/AgenticDeveloperHubSDK/Integrations/MCP/MailToolSource.swift:20-71` (seven `mail_*` tools). Hub mail reads the hub's Gmail worker tables (`HubMail/HubMailRecords.swift`: `integration.integration_email_messages` and `…_labels`), so its provider is `gmail` and its sync is `backend`.
- **Shape of `SyncPart` differs by language on purpose.** The spec gives Swift `sync: SyncPart?` with `.backend`/`.device` and TS `sync?: { location: 'backend' | 'device' }`; each follows its spec block literally rather than one bending to the other.

## Phase 1: wave 2 results

- `tools/sync_catalog.py` has a `--repo` seam so its tests run against a temp tree; `validate()` is separate from `render()` so a bad catalog fails before anything is written (8b4d36b).
- `tools/find_consumers.py` takes an `integrations_root` keyword for tests and skips files over 2 MB (55ce581). Its one run (`python3 tools/find_consumers.py`, exit 0) found 21 consumers, none mixed, and 19 drift warnings: adhkitchen has no adhsdk pin, and 18 consumers' adhsdk copies do not know 65f8bf879. Two consumers were missing from the spec's lists — `websites/adregistrywebsite` (`@adh-sdk/adh-site-homes`) and `services/adhbackend` (a comment at `src/adh/src/vendor/sites-registry.ts:946`) — and are now on Phase 7.
- `.abstractr.json` gained a `web-toolchain` tier (4c8c33d), as in adhsdk: the presets, `tsconfig.base` and `vitest.setup` are build plumbing every web package may use, so `web-integrations-core` depends on it. Without it abstractr blocked core's `tsup.config.ts` and `vitest.config.ts`.
- `@adh-integrations/core` (082bfc6): adhsdk's `pnpm.overrides` copied verbatim; `patchedDependencies` dropped because the `@redocly` patch file is not here and nothing depends on it. `@types/node` added so the catalog test's `node:fs` import type-checks.
- Conventions (dbb3266): `cookr adopt --rdid adhintegrations` with roots `packages/apple/ADHIntegrations/Core` and `packages/web/packages/core/src` under `integrations/core`, and adhsdk's cookbook as a dependency. Cookbook uuid `e5c0d856-2aa0-45f3-b171-c548098fbdfb`. `vendored-adhsdk` is `shared: false` with "OPAQUE" in its `holds`, since abstractr has no opaque field. The installed cookr is 0.10.0, which cannot set `.cookr.json`'s `ignore` (see Waiting on you).
- Swift tests use Swift Testing, as adhsdk's `IntegrationsTests` does. `catalog/providers.json` is a resource of the test bundle, loaded through `Bundle(for:)` on a `final class` helper.
- `tools/xcgen.py` ran: it printed `ADHSDK_ROOT=../../../external/adhsdk` and generated `ADHIntegrations.xcodeproj`; the pbxproj's adhsdk reference path exists, and `xcodebuild -list` shows `ADHIntegrationsCore`, `ADHIntegrationsCoreTests` and adhsdk's schemes.

## Phase 1: the abstractr block

abstractr refuses `packages/apple/ADHIntegrations/Core/AuthMethod.swift` and `Core/IntegrationDescriptor.swift` ("`AuthMethod` is already exported by web-integrations-core"): the Swift and TypeScript twins share names by design, and the check compares names across every shared tier but the file's own. Merging the two core tiers into one would end it, but changing the guard's map to pass its own refusal is the user's call. Once cleared, the two files are:

```swift
/// How an integration's connection authenticates.
///
/// Copies adhbackend's `AuthMethod` union (`src/adh/src/integration/types.ts`)
/// in its order, plus `device` for integrations that need no hub credential.
public enum AuthMethod: String {
    case oauth
    case oauthInstance = "oauth_instance"
    case plaidLink = "plaid_link"
    case apiKey = "api_key"
    case appPassword = "app_password"
    case githubApp = "github_app"
    case device
}

extension AuthMethod: Sendable, Hashable, Codable, CaseIterable {}
```

```swift
/// One integration: its catalog provider and which of the five parts it has.
public struct IntegrationDescriptor {
    public let provider: String
    public let connection: ConnectionPart?
    public let sync: SyncPart?
    public let operationalUI: Bool
    public let configurationUI: Bool
    public let modelAccess: ModelAccessPart?

    public init(
        provider: String,
        connection: ConnectionPart? = nil,
        sync: SyncPart? = nil,
        operationalUI: Bool = false,
        configurationUI: Bool = false,
        modelAccess: ModelAccessPart? = nil
    ) {
        self.provider = provider
        self.connection = connection
        self.sync = sync
        self.operationalUI = operationalUI
        self.configurationUI = configurationUI
        self.modelAccess = modelAccess
    }
}

extension IntegrationDescriptor: Sendable, Hashable {}
```

Then `cc-xcbuild ADHIntegrationsCore` for macOS and generic iOS, and Task 6 (recipes).

Resolved by fixing abstractr instead (adtoolkit PR #88, abstractr 0.1.25): a name is a duplicate only in a language the new file can import. Both files landed at their own names in 56eab01; the core builds for macOS (`cc-xcbuild`) and generic iOS (`xcodebuild -destination 'generic/platform=iOS'`, exit 0).

## Phase 1: recipes

- `.cookr.json`'s `ignore` was hand-edited once to adhsdk's seven globs, with the user's go-ahead ("keep going" in answer to the question): cookr 0.23.10 still has no command that sets it. `cookr inventory` then lists only the 11 source files, and `cookr validate` passes.
- `cookr lint --since main` ran twice. Its convention and quality findings were fixed in the recipe parts by Sonnet fixers, one per recipe, then `cookr bump` (1.0.1, 1.0.1, 1.1.1) and `cookr confirm` on every claimed file. Left as cookr's: the lint wants a 1.0.0 history row, but `cookr bump` wrote the first row at 1.0.1.
- Product questions are pending Design Decisions in the recipes, not settled: a TypeScript runtime parser (`parseAuthMethod`); Kotlin's handling of an unknown string; a descriptor `id`; freezing the TypeScript constants; whether an absent web UI flag reads as false; whether Swift gets a `missingProviders`. `auth-method`'s `ts-no-runtime-guard` states today's gap and is reversed if the parser is approved.
- Tests the recipes name but nothing backs yet (taken out of the Design Decisions, since they are work, not choices):
  - auth-method: Swift tests for vectors 004–009, a TypeScript `// @ts-expect-error` test for 010, and a test for 012; then unit-test-coverage can be `passed`.
  - integration-descriptor: web tests on fixture descriptors for vectors 002, 003, 005, 006, 008, 011, 013 and 014.
  - descriptors: a test comparing `gmailMail`'s `mcpTools` with adhsdk's `MailToolSource`. The code behind a descriptor `id` and frozen TypeScript constants waits on those two decisions.

## Phase 1: code review

- `/code-review medium` (review `2026-12-03-live-claude-claude-opus-5-5-1bcd`, on ea37519) found 9 issues; each is fixed in its own commit with a `Review-Finding:` line, and `teambench live fixes` recorded the answer key. `sync_catalog.py --check` now exits 3 when adhbackend is absent, after checking the committed copy is well formed.
- One bug the review missed: the web catalog test never ran under jsdom (`import.meta.url` is not a `file:` URL there); it now runs in the node environment (67e04ac).

## Phase 2: what moved

- Apple targets in `packages/apple/ADHIntegrations/project.yml`: `ADHIntegrationsMail` (5 Swift files), `ADHIntegrationsGmail` (16), `ADHIntegrationsHubMail` (5), `ADHIntegrationsHubMailBridge` (4), `ADHIntegrationsGmailUI-macOS` (8, from adhsdk `macOS/Features/Integrations/`) and `ADHIntegrationsGmailUI-iOS` (5, split from temporaltoolkit's `EmailTouchViewControllers.swift`). Each has its tier in `.abstractr.json`.
- Test targets: `ADHIntegrationsGmailTests` (adhsdk's Integrations tests), `ADHIntegrationsHubMailTests`, `ADHIntegrationsHubMailBridgeTests`, `ADHIntegrationsGmailUI-macOSTests` (the five macOS UI tests) and a new `ADHIntegrationsGmailUI-iOSTests`.
- adhsdk and temporaltoolkit are unchanged: the submodule has no tracked changes and its pin is the one Phase 1 committed.

## Phase 2: two copies until Phase 8

`ADHIntegrationsGmailUI-macOS` needs `ComposableSettings` from `AgenticDeveloperHubSDKMacOS`, and that framework still links adhsdk's `AgenticDeveloperHubSDKIntegrations`. So an app linking the macOS UI target loads both copies of the integrations code until Phase 8 drops adhsdk's. The clang module verifier rejects the duplicate Objective-C class names (`IntegrationsSettingsPanel`, `MailBrowserViewController`), so the target sets `ENABLE_MODULE_VERIFIER: NO`; delete that line in Phase 8. The macOS UI test target embeds the whole adhsdk closure for the same reason.

Both copies in one process also means two `GmailQuotaPacer.shared`s, two sync schedulers, two writers of the `integrations.gmail.*` Keychain items and two loggers on the same subsystems, and two syncing copies would together exceed Google's per-user quota (review finding f3). The fix is a runtime guard in this repo, since adhsdk stays unchanged: `Gmail/Support/AdhsdkIntegrationsCopy.swift` looks for adhsdk's `AgenticDeveloperHubSDKIntegrations.framework` among the process's loaded images, and where it is loaded this copy stands down. `MailIntegrationService.start` starts no scheduler, and `GmailRESTClient.makeRequest`, the one path every Gmail call takes, throws `AdhsdkIntegrationsCopy.Refused` before it touches the token or the pacer; both log a fault. adhsdk's copy keeps working, so at most one copy talks to Gmail in any process. Not embedding adhsdk's copy in the UI test bundle was not an option: `AgenticDeveloperHubSDKMacOS` links it, so the bundle would not load. Phase 8 deletes the type and its two call sites.

## Phase 2: recipes

- 31 `integrations/*` recipes were copied from adhsdk's cookbook through `cookr convert`, repointed to this repo's paths, claimed with `cookr implements`, patch-bumped and confirmed. `cookr validate` passes and `cookr status` shows 0 uncovered, 0 unverified.
- `cookr check` still lists `hub-mail-web-client` ("validate against 1.2.1"): its web claim `packages/web/packages/hub-mail/src/` does not exist until Phase 3 copies `@adh-sdk/hub-mail`.
- The three core recipes now record their backing tests (auth-method 1.0.2, integration-descriptor 1.0.2, descriptors 1.1.2) and their unit-test coverage is `passed`.

## Phase 2: Phase 1's backing tests

Written: `Tests/ADHIntegrationsCoreTests/AuthMethodTests.swift` (auth-method 003–009), `IntegrationDescriptorFixtureTests.swift` (integration-descriptor 002, 003), `Tests/ADHIntegrationsGmailTests/GmailMailDescriptorTests.swift` (descriptors-010, the `mcpTools` against `MailToolSource`), and `packages/web/packages/core/src/__tests__/auth-method.test.ts` (003, 010–012) and `integration-descriptor.test.ts` (005, 006, 008, 011, 013, 014). Still parked: descriptors-009 (`no-load-side-effects`), and the tests behind a descriptor `id` and frozen TypeScript constants, which wait on those decisions.

## Phase 2: build evidence

Compiled only; no test ran and no review ran, as the brief says.

- `cc-xcbuild <scheme> --project packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj` (macOS): `ADHIntegrationsMail`, `ADHIntegrationsGmail`, `ADHIntegrationsHubMail`, `ADHIntegrationsHubMailBridge`, `ADHIntegrationsGmailUI-macOS` — each "ok".
- `xcodebuild build -destination generic/platform=iOS`: `ADHIntegrationsMail`, `ADHIntegrationsHubMailBridge` (with `HubMail`), `ADHIntegrationsGmailUI-iOS` — "BUILD SUCCEEDED".
- `xcodebuild build-for-testing -destination platform=macOS,arch=arm64`: `ADHIntegrationsCore`, `ADHIntegrationsGmail`, `ADHIntegrationsHubMail`, `ADHIntegrationsHubMailBridge`, `ADHIntegrationsGmailUI-macOS` — "TEST BUILD SUCCEEDED".
- `xcodebuild build-for-testing -destination 'generic/platform=iOS Simulator'`: `ADHIntegrationsGmailUI-iOS` — "TEST BUILD SUCCEEDED".
- `cd packages/web && pnpm -r lint && pnpm -r build`: both exit 0; lint type-checks the new tests, including the `@ts-expect-error` line.
