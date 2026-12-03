# adh-split Phase 2 — Apple integrations move into adhintegrations Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The seven `ADHIntegrations…` targets build in `packages/apple/ADHIntegrations/` and their tests compile, copied from adhsdk and temporaltoolkit; adhsdk is unchanged.

**Architecture:** One XcodeGen project gains six frameworks and five test bundles, reaching adhsdk's targets through the `AgenticDeveloperHubSDK` and `AgenticDeveloperHubClient` project references and its Swift packages through the machine's shared package folder. Recipes move through cookr with their UUIDs.

**Tech Stack:** Swift 6.4 (strict concurrency, warnings as errors), XcodeGen 2.47, cookr 0.23.10, versionr, pnpm/vitest for the web tests.

**Design:** `docs/superpowers/specs/2026-12-03-adh-split-phase-2-design.md`.

## Global Constraints

- Compile only: run no test and no code review. Builds go through `python3 tools/xcgen.py`, then `cc-xcbuild` or raw `xcodebuild` with the `-derivedDataPath` `cc-xcbuild --print-derived-data` prints.
- `external/adhsdk` and temporaltoolkit are read-only.
- Recipes, `.cookr.json` and `cookbook/index.json` change only through the `cookr` CLI. Never set `CC_ALLOW_ABSTRACTR`.
- Scripts are Python. Git commands are plain and separate; stage only your own paths; commit with `git commit -F <scratch file>`, ending `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; push after each task.
- Never bump a version.

## Waves

As `playbook_waves.py` computes them (it serializes tasks that name the same file or command):

- Wave 1: Tasks 1 and 6.
- Wave 2: Task 2. Wave 3: Task 3. Wave 4: Task 4.
- Wave 5: Tasks 5 and 7.

---

### Task 1: Mail, Gmail, HubMail and HubMailBridge targets and their tests

**Depends on:** none
**Files:**
- Modify: `packages/apple/ADHIntegrations/project.yml`, `.abstractr.json`
- Create: `packages/apple/ADHIntegrations/Mail/`, `Gmail/`, `HubMail/`, `HubMailBridge/` (copies of adhsdk `Mail/`, `Integrations/`, `HubMail/`, `HubMailBridge/`)
- Create: `packages/apple/ADHIntegrations/Tests/ADHIntegrationsGmailTests/` (with `Fixtures/`, `Support/`), `Tests/ADHIntegrationsHubMailTests/`, `Tests/ADHIntegrationsHubMailBridgeTests/`

- [ ] **Step 1:** Add the four shared tiers to `.abstractr.json` (`apple-integrations-mail`, `-gmail`, `-hub-mail`, `-hub-mail-bridge`, each `imported_as` its module); `abstractr map` lists them.
- [ ] **Step 2:** Copy the sources and tests; rename imports per the design's table.
- [ ] **Step 3:** Add `packages:` (GRDB, AppAuth, swift-openapi-runtime, swift-http-types, swift-openapi-urlsession), the `AgenticDeveloperHubClient` project reference, the four frameworks, three test bundles and four schemes to `project.yml`, with adhsdk's dependency lists renamed.
- [ ] **Step 4:** `python3 tools/xcgen.py`; `cc-xcbuild` each scheme for macOS; generic iOS for Mail, HubMail and HubMailBridge; `build-for-testing` for the three test bundles.
- [ ] **Step 5:** Commit and push.

### Task 2: ADHIntegrationsGmailUI-macOS and its tests

**Depends on:** 1
**Files:**
- Modify: `packages/apple/ADHIntegrations/project.yml`, `.abstractr.json`
- Create: `packages/apple/ADHIntegrations/GmailUI-macOS/` (copy of adhsdk `macOS/Features/Integrations/`), `Tests/ADHIntegrationsGmailUI-macOSTests/` (the five files of `Tests/AgenticDeveloperHubSDKMacOSTests/Integrations/`)

- [ ] **Step 1:** Add tier `apple-integrations-gmail-ui-macos` (depends on gmail and mail).
- [ ] **Step 2:** Copy and rename; the tests' `@testable import AgenticDeveloperHubSDKMacOS` becomes `@testable import ADHIntegrationsGmailUI`.
- [ ] **Step 3:** Framework `ADHIntegrationsGmailUI-macOS` (`PRODUCT_NAME: ADHIntegrationsGmailUI`), test bundle, scheme.
- [ ] **Step 4:** xcgen, `cc-xcbuild`, `build-for-testing`. Commit and push.

### Task 3: ADHIntegrationsGmailUI-iOS and its tests

**Depends on:** 2
**Files:**
- Modify: `packages/apple/ADHIntegrations/project.yml`, `.abstractr.json`
- Create: `packages/apple/ADHIntegrations/GmailUI-iOS/` (five files split from temporaltoolkit's `EmailTouchViewControllers.swift`), `Tests/ADHIntegrationsGmailUI-iOSTests/EmailTouchMessageTextTests.swift`, `Tests/ADHIntegrationsGmailUI-iOSTests/EmailTouchListPlaceholderTests.swift`

- [ ] **Step 1:** Add tier `apple-integrations-gmail-ui-ios` (depends on mail).
- [ ] **Step 2:** Split the file one entity per file, `public` where temporaltoolkit's `EmailApp.swift` reaches it; behaviour unchanged.
- [ ] **Step 3:** Tests for `EmailTouchMessageViewController.text(for:)` and the list placeholder text per load state.
- [ ] **Step 4:** Framework (`PRODUCT_NAME: ADHIntegrationsGmailUI`, iOS), test bundle, scheme; xcgen; build for generic iOS and `build-for-testing` on `generic/platform=iOS Simulator`. Commit and push.

### Task 4: the tests the Phase 1 recipes name

**Depends on:** none
**Files:**
- Create: `packages/apple/ADHIntegrations/Tests/ADHIntegrationsCoreTests/AuthMethodTests.swift`, `Tests/ADHIntegrationsCoreTests/IntegrationDescriptorFixtureTests.swift`
- Create: `packages/web/packages/core/src/__tests__/auth-method.test.ts`, `packages/web/packages/core/src/__tests__/integration-descriptor.test.ts`
- Modify (cookr workflow: parts, then `cookr compile`, `cookr bump`, `cookr confirm`): `cookbook/integrations/core/auth-method/`, `cookbook/integrations/core/integration-descriptor/`

- [ ] **Step 1:** Swift: auth-method 003–009, integration-descriptor 002, 003.
- [ ] **Step 2:** TypeScript: auth-method 003, 010, 011, 012; integration-descriptor 005, 006, 008, 011, 013, 014.
- [ ] **Step 3:** `build-for-testing` `ADHIntegrationsCore` (macOS); `pnpm --filter @adh-integrations/core run lint` and `build` (type-checks the `@ts-expect-error`).
- [ ] **Step 4:** Mark the vectors tested in the recipes; `cookr validate`. Commit and push.

### Task 5: the 31 integrations recipes

**Depends on:** 1, 2, 3
**Files:**
- Create (through cookr): `cookbook/integrations/` source folders for the 31 recipes; `cookbook/index.json`
- Modify (through cookr): `.cookr.json` (roots for the new folders, if `cookr inventory` needs them)

- [ ] **Step 1:** Prefix the nine bare adhsdk links in scratch copies of the docs (`prefix_links.py`), then `cookr convert --out`, `cookr compile --target doc`, `cookr update`.
- [ ] **Step 2:** `cookr implements` each recipe at its new path (apple); `cookr confirm`.
- [ ] **Step 3:** `cookr validate` passes. Commit and push.

### Task 6: the ADHIntegrations versionr product

**Depends on:** none
**Files:**
- Modify: `.versionr.json`

- [ ] **Step 1:** Add the `ADHIntegrations` entry exactly as `versionr --json init --dry-run --force` prints it; `versionr check` and `versionr show`. Commit and push.

### Task 7: the descriptors test against MailToolSource, notes and checklist

**Depends on:** 1, 4
**Files:**
- Create: `packages/apple/ADHIntegrations/Tests/ADHIntegrationsGmailTests/GmailMailDescriptorTests.swift`
- Modify: `packages/apple/ADHIntegrations/project.yml` (Gmail tests link Core), `docs/superpowers/plans/2026-12-03-adh-split-notes.md`, `docs/superpowers/plans/2026-12-03-adh-split.md`

- [ ] **Step 1:** Test that `IntegrationDescriptor.gmailMail.modelAccess?.mcpTools` equals `MailToolSource.toolDefinitions()` names in order; `build-for-testing`.
- [ ] **Step 2:** Notes and checklist marks. Commit and push.
