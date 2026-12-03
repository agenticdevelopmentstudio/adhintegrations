# adh-split Phase 2 — Apple integrations move into adhintegrations

Parent spec: `docs/superpowers/specs/2026-12-03-three-repo-split-design.md` ("What moves where", Apple table and the bullets under it).
Checklist: `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 2.

## Goal

The seven `ADHIntegrations…` targets build in `packages/apple/ADHIntegrations/`, and their test targets compile (`build-for-testing`). The code is a copy of adhsdk's and temporaltoolkit's, renamed. adhsdk and temporaltoolkit are not touched: this phase only reads them. No test runs and no review happens in this phase.

## Where each target comes from

All source paths are under adhsdk `packages/apple/AgenticDeveloperHubSDK/` (submodule at 80010f54), except the iOS UI.

| New target | Folder here | From | Platforms |
|---|---|---|---|
| `ADHIntegrationsCore` | `Core/` | Phase 1 | macOS, iOS |
| `ADHIntegrationsMail` | `Mail/` | `Mail/` (`AgenticDeveloperHubSDKMail`, project.yml:900) | macOS, iOS |
| `ADHIntegrationsGmail` | `Gmail/` | `Integrations/` (`AgenticDeveloperHubSDKIntegrations`, project.yml:1096): Auth, CLI, Gmail, MCP, Service, Store, Support | macOS |
| `ADHIntegrationsHubMail` | `HubMail/` | `HubMail/` (project.yml:833) | macOS, iOS |
| `ADHIntegrationsHubMailBridge` | `HubMailBridge/` | `HubMailBridge/` (project.yml:918) | macOS, iOS |
| `ADHIntegrationsGmailUI-macOS` | `GmailUI-macOS/` | `macOS/Features/Integrations/` (8 files, part of `AgenticDeveloperHubSDKMacOS`) | macOS |
| `ADHIntegrationsGmailUI-iOS` | `GmailUI-iOS/` | temporaltoolkit `packages/apple/TemporalDesktop/Sources/DesktopApps/Email/EmailTouchViewControllers.swift` (8b63531) | iOS |

Test targets, under `Tests/`:

| New test target | From |
|---|---|
| `ADHIntegrationsGmailTests` | `Tests/AgenticDeveloperHubSDKIntegrationsTests` (15 test files, `Support/`, `Fixtures/`) |
| `ADHIntegrationsHubMailTests` | `Tests/AgenticDeveloperHubSDKHubMailTests` (4 files) |
| `ADHIntegrationsHubMailBridgeTests` | `Tests/AgenticDeveloperHubSDKHubMailBridgeTests` (3 files) |
| `ADHIntegrationsGmailUI-macOSTests` | `Tests/AgenticDeveloperHubSDKMacOSTests/Integrations/` (5 files) |
| `ADHIntegrationsGmailUI-iOSTests` | new: the temporaltoolkit views had no tests |

## Renames

Every `import` and `@testable import` of a moved module is renamed; nothing else in the copied adhsdk code changes.

| adhsdk module | adhintegrations module |
|---|---|
| `AgenticDeveloperHubSDKMail` | `ADHIntegrationsMail` |
| `AgenticDeveloperHubSDKIntegrations` | `ADHIntegrationsGmail` |
| `AgenticDeveloperHubSDKHubMail` | `ADHIntegrationsHubMail` |
| `AgenticDeveloperHubSDKHubMailBridge` | `ADHIntegrationsHubMailBridge` |
| `AgenticDeveloperHubSDKMacOS` (in the five UI tests' `@testable import`) | `ADHIntegrationsGmailUI` |

The UI files keep `import AgenticDeveloperHubSDKMacOS` (for `ComposableSettings` and `RefusalFeedback`, both `public`: `macOS/SystemIntegration/ComposableSettingsWindow/ComposableSettings.swift:8`, `macOS/UI/RefusalFeedback.swift:22`) and `AgenticDeveloperHubSDKCoreMacOS`/`Core`, which stay in adhsdk.

Logger subsystems (`com.agenticdeveloperhub.integrations`, `com.agenticdevelopmentstudio.hubmail`) keep their strings, so a log filter keeps working across the move.

## Dependencies

Each target keeps adhsdk's dependency list, with moved targets renamed and the rest reached across the project reference (`AgenticDeveloperHubSDK/<Target>`).

- `ADHIntegrationsMail`: GRDB.
- `ADHIntegrationsGmail`: Mail, `AgenticDeveloperHubSDKCore`, `AIPluginKit`, `AgenticDeveloperHubSDKDatabase`, GRDB, AppAuth.
- `ADHIntegrationsHubMail`: `HubSync`, `Sync`, `SyncGRDB`, `Database`, GRDB, `libsqlite3.tbd`, `AgenticDeveloperHubClient` and `AgenticDeveloperHubAuth`, OpenAPIRuntime, HTTPTypes.
- `ADHIntegrationsHubMailBridge`: Mail, HubMail, `AgenticDeveloperHubSDK-macOS`/`-iOS`, `HubAuth-macOS`/`-iOS` (destination filters), `HubSync`, `Sync`, `Database`, the two client targets, OpenAPIRuntime, HTTPTypes.
- `ADHIntegrationsGmailUI-macOS`: Gmail, Mail, `AgenticDeveloperHubSDKMacOS`, `AgenticDeveloperHubSDKCoreMacOS`, `AgenticDeveloperHubSDKCore`.
- `ADHIntegrationsGmailUI-iOS`: Mail.

Two new project-level references:

- **Packages**, from the same machine-wide folder adhsdk uses: `${HOME}/Library/Developer/SharedPackages/{GRDB.swift, AppAuth-iOS, swift-openapi-runtime, swift-http-types, swift-openapi-urlsession}`. The generated project is not committed, so the home path in it never reaches git, and adhsdk's `postGenCommand` (which makes that path portable) stays out.
- **`AgenticDeveloperHubClient`**, at `${ADHSDK_ROOT}/packages/apple/AgenticDeveloperHubClient/AgenticDeveloperHubClient.xcodeproj`: the same project adhsdk references, so a workspace holding both builds it once.

Until Phase 8, `AgenticDeveloperHubSDKMacOS` still links adhsdk's own `AgenticDeveloperHubSDKIntegrations`, so the macOS UI target loads both copies. They are different modules, so nothing clashes at compile time; Phase 6 moves consumers and Phase 8 removes adhsdk's copy.

## The iOS views

`EmailTouchViewControllers.swift` declares five internal types in one file inside `#if os(iOS)`. In a framework they must be `public` to be used by temporaltoolkit's `EmailApp.swift` (Phase 6), and the Swift policy is one entity per file. So the file splits into `EmailTouchLoadState.swift`, `EmailTouchListViewController.swift`, `EmailTouchAccountsViewController.swift`, `EmailTouchMessagesViewController.swift` and `EmailTouchMessageViewController.swift`, each `public` where `EmailApp` reaches it, behaviour unchanged. The target is iOS only, so the `#if os(iOS)` guard goes.

## Tiers

`.abstractr.json` gains one shared tier per new source folder, each `imported_as` its module, with `depends_on` following the target graph: mail and hub-mail at the bottom, gmail on mail, the bridge on mail and hub-mail, the macOS UI on gmail and mail, the iOS UI on mail. Tests stay in `apple-project`.

## Recipes

The 31 `integrations/*` recipes are copied from adhsdk's cookbook with `cookr convert --out`, which keeps each recipe's UUID, then `cookr compile --target doc` and `cookr update`. A trial in the scratchpad showed `cookr validate` refuses nine bare links into adhsdk's cookbook in five recipes (google-authorizer, mail-command-line, hub-mail, integrations-settings-panel, integrations-schema). They are written `eb43aec5-c57d-48c2-acc5-f3ebae99aec1/<uuid>` (adhsdk's cookbook uuid) in the docs fed to `convert`, the form cookr's own error names, after which the trial validates. Each recipe's implementation is then claimed at its new path with `cookr implements` and confirmed. adhsdk's copies are retired in Phase 8. `hub-mail-web-client` moves too (it is in the 31); its web implementation is claimed in Phase 3.

## Versioning

`versionr init --dry-run --force` detects `ADHIntegrations` (format `xcodegen`, `packages/apple/ADHIntegrations/project.yml`). Running `init --force` for real would also rename the root product after the worktree directory and add the web packages that are Phase 3's, and versionr has no command that adds one product. So the detected entry is added to `.versionr.json` as versionr printed it, and `versionr check` and `versionr show` confirm it. No version is bumped.

## Tests the Phase 1 recipes name

From the notes ("Phase 1: recipes"):

- `auth-method`: Swift vectors 003–009 in `Tests/ADHIntegrationsCoreTests/AuthMethodTests.swift`; TypeScript 003, 010 (`// @ts-expect-error`, checked by `tsc`), 011 and 012 in `src/__tests__/auth-method.test.ts`.
- `integration-descriptor`: Swift fixtures 002 and 003 in `Tests/ADHIntegrationsCoreTests/IntegrationDescriptorFixtureTests.swift`; web fixtures 005, 006, 008, 011, 013 and 014 in `src/__tests__/integration-descriptor.test.ts`.
- `descriptors`: `gmailMail.modelAccess.mcpTools` equals `MailToolSource.toolDefinitions()` names, in `Tests/ADHIntegrationsGmailTests/GmailMailDescriptorTests.swift`, which can now link both modules.

Parked with their decisions: anything that needs a descriptor `id` or frozen TypeScript constants.

## Proof

`python3 tools/xcgen.py`, then for each scheme `cc-xcbuild <scheme>` (macOS) and an iOS build where the target supports it, then `build-for-testing` for each test target. No `test` action runs.
