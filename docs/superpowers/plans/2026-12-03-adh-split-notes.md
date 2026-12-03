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

## Phase 3: what moved

- `@adh-integrations/hub-api` (`packages/web/packages/hub-api/`): `integrations.ts`, `wire.ts`, `index.ts` from `@adh-sdk/data` `src/integrations/`, plus `__tests__/{integrations.test.ts, oauth-state.test.ts, v1-fetch.ts}`. The relative `../http`/`../client-helpers` imports now come from `@adh-sdk/data` and `@adh-sdk/auth/client`.
- `@adh-integrations/pane` (`packages/web/packages/pane/`): all 45 files of `@adh-sdk/integrations` (20 sources, 19 tests, `sources.css`, five config files), plus a new `src/test/vitest-setup.ts` and `src/__tests__/exports.test.ts`. The rename touched 38 lines of `@adh-sdk/data/integrations`, not the 37 the design counted; adhsdk's copy has 38 too.
- `@adh-integrations/hub-mail` (`packages/web/packages/hub-mail/`): the 10 files of `@adh-sdk/hub-mail`. No source line named the old package.
- `@adh-integrations/mail-ui` (`packages/web/packages/mail-ui/`): temporaltoolkit's `mail-browser-model.ts`, its test and `mail-browser-view.tsx`, flattened into `src/`, with a new `index.ts`, `mail-browser-view.test.tsx` and `__tests__/hub-mail-fit.test.ts`.
- Each package is `0.1.0`, has its tier in `.abstractr.json` and its product in `.versionr.json` (with `core`).
- adhsdk and temporaltoolkit are unchanged: `git status --porcelain` in the submodule prints nothing.

## Phase 3: building against adhsdk

- **Prerequisite.** Run `python3 tools/adhsdk_web.py` before `pnpm install` here. It installs adhsdk's web workspace (`--frozen-lockfile`) and builds `auth`, `crud`, `data`, `resource` and `ui` with their dependencies, writing only ignored `node_modules/` and `dist/` in the submodule. It runs the `pnpm` on `PATH` rather than the `packageManager` version adhsdk pins (9.15.9). There is no corepack here, and pnpm 12 installed adhsdk's v9 lockfile and built cleanly.
- **One React in tests.** `integrationVitest` sets `resolve.dedupe`, by default `['react', 'react-dom']`, because a `link:`ed `@adh-sdk` package resolves by its real path into `external/adhsdk`. `tsc` found no second `@types/react`, so no package needed the `paths` fallback.
- **The pane's `tsconfig.json` excludes its tests,** as adhsdk's does. Without that, lint reported about 100 errors in the copied tests: jest-dom matcher types, `vi.fn` tuple indexes and a mock shape. So `lint` type-checks the pane's sources only, and `exports.test.ts` is not type-checked. mail-ui's `tsconfig.json` keeps its tests in, so `tsc --noEmit` checks `hub-mail-fit.test.ts`, and it passes: `HubMailClient` fits `DesktopMailClient` with no mismatching member.
- hub-mail adds `esbuild-plugin-preserve-directives` as a devDependency, because the shared tsup preset imports it.
- `abstractr check <file> --new` exits 1 on each package with only the ADVISE `shared_tier_new` finding. No block, and no duplicate in `abstractr exports`.

## Phase 3: recipes

- `adh/hub/integrations` is now `integrations/hub-api` (UUID `45c318d7-…` kept). It is at 1.1.2, claimed and confirmed for web at `packages/web/packages/hub-api/src/`. Its Platform Notes still describe the adhsdk source files (`packages/web/packages/data/src/integrations/…`), because only the `references` list was repointed.
- `hub-mail-web-client` 1.2.1 was read against `packages/web/packages/hub-mail/src/`. All 17 requirements match, and it is confirmed for web. One point the recipe leaves open: `accounts()` maps a missing connection `status` to `'active'`.
- New: `integrations/mail-ui` (`aaaaf2b4-f7b8-4732-8376-91edb6a9dd60`) and `integrations/pane` (`fe75c37d-af15-4409-8a51-fb9a8d87d88d`). Their roots were added with `cookr adopt`, and each was written from a brief, then given a separate verify pass, claimed on its `src/` directory and confirmed at 1.0.0.
  - `cookr prompt extract <name>` finds nothing for a package name, because cookr names components after source files. The briefs came from `--tier integrations/<name>`, one per file, identical apart from the source. Each package got one recipe, as the plan asks.
  - mail-ui's recipe has three open questions: the reader stays on "Loading…" when `message()` fails or resolves to null, the view never calls `model.cancel()` on unmount, and contrast.
- `.cookr.json` ignores `**/*.test.ts` but not `*.test.tsx`, so `cookr inventory` lists the `.test.tsx` files as components. The directory claims cover them, and `cookr status` shows 0 uncovered.

## Phase 3: build evidence

Built and type-checked only; no test ran and no review ran.

- `python3 tools/adhsdk_web.py`: `"ok": true`.
- `cd packages/web && pnpm -r lint && pnpm -r build`: both exit 0, with `lint: Done` and `build: Done` for core, hub-api, pane, hub-mail and mail-ui.
- `versionr check` exits 0; `cookr validate` passes (37 artifacts); `cookr status`: 0 uncovered; `cookr check --branch`: nothing to do.
