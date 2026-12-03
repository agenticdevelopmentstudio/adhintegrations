# adh-split Phase 1 — adhintegrations foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** adhintegrations becomes a real repo: adhsdk's conventions, an `external/adhsdk` submodule, the shared integration types in Swift and TypeScript, a checked-in provider catalog, and the consumer scan.

**Architecture:** One XcodeGen project (`packages/apple/ADHIntegrations/project.yml`) holds `ADHIntegrationsCore` and its tests; `tools/xcgen.py` exports `ADHSDK_ROOT` and runs xcodegen. One pnpm workspace (`packages/web/`) holds `@adh-integrations/core`. `catalog/providers.json` is generated from adhbackend by `tools/sync_catalog.py`; both languages' tests read it. `tools/find_consumers.py` reads its name mapping from `tools/consumer_names.json`.

**Tech Stack:** Swift (adhsdk's settings: `SWIFT_VERSION "6.4"`, strict concurrency complete, macOS/iOS 26.0), XcodeGen 2.47, pnpm 9.15.9, tsup 8, TypeScript 5, vitest 4, Python 3 (stdlib only), cookr 0.13.

**Spec:** `docs/superpowers/specs/2026-12-03-three-repo-split-design.md` (sections "The shared abstraction", "How consumers wire the new repos" — Apple, "Repo conventions for both new repos", and the `find_consumers.py` rules under "Rollout").

## Global Constraints

- Run no tests and no code review in this phase. Write every test; build the code and run the scripts.
- Scripts are Python, never shell. Python tests are pytest-style `tools/<name>_test.py` beside the script (adhsdk's convention).
- Generated code is never committed: `*.xcodeproj`, `node_modules/`, `dist/`, `DerivedData/` are gitignored. `catalog/providers.json` is generated *content* whose input lives in another repo, so it is committed.
- Swift: one entity per file; nested types and protocol conformances in extensions; Swift 6 strict concurrency; every public type `Sendable`.
- Xcode builds use `cc-xcbuild` (or the path `cc-xcbuild <scheme> --print-derived-data` prints). Never a temp `-derivedDataPath`.
- Recipes, `.cookr.json` and `cookbook/index.json` change only through the `cookr` CLI.
- Never edit adhsdk's own repo; the submodule copy is read-only. Deploy nothing.
- Commit only your own paths: `git add <new files>` then `git commit --only <paths>` (retry if the index lock is held), trailers `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_01579aQiw8GNbmuaXcabu8Xa`, then `git push`.

## Decided values (every task uses these exactly)

- **Provider ids** come from adhbackend `src/adh/src/integration/providers/catalog.ts` (`PROVIDER_CATALOG`, 27 entries). **AuthMethod** union from `src/adh/src/integration/types.ts:23-29`: `oauth`, `oauth_instance`, `plaid_link`, `api_key`, `app_password`, `github_app`; both languages add `device`.
- **`gmailMail`**: provider `gmail`; connection auth methods `[oauth]` (on-device Google OAuth, `GoogleAuthorizer`); sync `device` (`GmailSyncWorker`); operationalUI `true` (the mail browser); configurationUI `true` (Gmail settings); modelAccess MCP tools, in this order: `mail_list_accounts`, `mail_list_labels`, `mail_list_messages`, `mail_get_message`, `mail_get_thread`, `mail_modify_labels`, `mail_move_messages` (adhsdk `Integrations/MCP/MailToolSource.swift:20-71`).
- **`hubMail`**: provider `gmail`; connection `[oauth]` (the hub's Gmail connection); sync `backend`; operationalUI `false`; configurationUI `false`; no modelAccess.
- **`catalog/providers.json`** shape (2-space indent, trailing newline, catalog order):
  ```json
  {
    "generatedBy": "tools/sync_catalog.py",
    "source": "adhbackend/src/adh/src/integration/providers/catalog.ts",
    "authMethods": ["oauth", "oauth_instance", "plaid_link", "api_key", "app_password", "github_app"],
    "providers": [{ "id": "google-calendar", "authMethod": "oauth" }, ...]
  }
  ```
- **`ADHSDK_ROOT`** is exported relative to the project directory `packages/apple/ADHIntegrations/`: `../../../../adhsdk` when the repo's parent directory is named `external` and holds `adhsdk/packages/apple/AgenticDeveloperHubSDK/AgenticDeveloperHubSDK.xcodeproj`; otherwise `../../../external/adhsdk`. XcodeGen 2.47 expands `${ADHSDK_ROOT}` in `projectReferences.path` (checked in the scratchpad: the generated pbxproj held the expanded path, and an unset variable fails spec validation), so no `project.local.yml` fallback is needed.

## Review Focus

1. `xcgen.py` run from inside a consumer's `external/adhintegrations` whose sibling `../adhsdk` is missing its Xcode project → falls back to the repo's own submodule, never a dangling path (Task 2 test).
2. `sync_catalog.py` against a catalog with a duplicated id or an `authMethod` outside the union → exits non-zero naming the entry (Task 1b test).
3. `find_consumers.py` meets adhsdk, adhintegrations or adhfeatures themselves (they define the names) → they are not reported as consumers, so the scan is not mixed by construction (Task 4 test).
4. `find_consumers.py` sees `@adh-sdk/hub-mail` and `AgenticDeveloperHubSDKHubMailBridge`: the longer name must not also count as `AgenticDeveloperHubSDKHubMail` (word-boundary test, Task 4).
5. A descriptor whose provider is misspelled → the Swift and TS catalog tests fail by name (Tasks 2 and 3 tests, a negative-case helper test).

---

### Task 1a: adhsdk submodule and .gitignore

**Depends on:** none
**Files:**
- Create: `.gitmodules`, `external/adhsdk` (submodule of https://github.com/agenticdevelopmentstudio/adhsdk.git at adhsdk main)
- Modify: `.gitignore` (append node_modules/, DerivedData/ and *.xcodeproj; keep every existing line)

**Interfaces:**
- Produces: the adhsdk checkout at external/adhsdk that Tasks 2, 4 and 5 read.

- [ ] **Step 1:** `git submodule add https://github.com/agenticdevelopmentstudio/adhsdk.git external/adhsdk`; check out `origin/main` in it.
- [ ] **Step 2:** Verify `external/adhsdk/packages/apple/AgenticDeveloperHubSDK/AgenticDeveloperHubSDK.xcodeproj/project.pbxproj` and `external/adhsdk/cookbook/cookbook.json` exist.
- [ ] **Step 3:** Append the three ignore lines; commit `.gitmodules external/adhsdk .gitignore`; push.

### Task 1b: provider catalog sync

**Depends on:** none
**Files:**
- Create: `tools/sync_catalog.py`, `tools/sync_catalog_test.py`, `catalog/providers.json`

**Interfaces:**
- Produces: `catalog/providers.json` (shape above); `parse_catalog(catalog_ts: str) -> list[dict]`, `parse_auth_methods(types_ts: str) -> list[str]`, `render(providers, auth_methods) -> str`, `main(argv) -> int`.
- CLI: `python3 tools/sync_catalog.py [--backend PATH] [--check]`. `--backend` defaults to `$ADHBACKEND_ROOT`, else `~/Development/projects/services/adhbackend`. Without `--check` it writes the file. With `--check` it writes nothing and exits 1, printing `catalog/providers.json is stale; run tools/sync_catalog.py`, when the rendered text differs from the checked-in file.

- [ ] **Step 1: Write tests** in `tools/sync_catalog_test.py`: `test_parses_ids_and_auth_methods_in_order` (two-entry fixture string → `[{"id": "a", "authMethod": "oauth"}, {"id": "b", "authMethod": "api_key"}]`); `test_parses_auth_method_union` (fixture of the `types.ts` union → the six values in order); `test_duplicate_id_fails`; `test_unknown_auth_method_fails`; `test_entry_without_auth_method_fails`; `test_check_reports_stale` (tmp backend + tmp repo, stale file → exit 1, unchanged file); `test_check_passes_when_current` (exit 0).
- [ ] **Step 2: Implement** with stdlib regex over `PROVIDER_CATALOG`'s array body (`providerId: '…'` pairs with the next `authMethod: '…'` in the same entry). Fail fast (exit 2, message names the provider) on zero entries, a duplicate id, a missing authMethod, or an authMethod not in the union. Missing backend path → exit 2 naming the path.
- [ ] **Step 3: Run it** `python3 tools/sync_catalog.py` then `python3 tools/sync_catalog.py --check` → exit 0; `catalog/providers.json` lists 27 providers including `gmail`.
- [ ] **Step 4: Commit** the three files; push.

### Task 2: ADHIntegrationsCore (Swift), project.yml and xcgen.py

**Depends on:** 1a, 1b
**Files:**
- Create: `packages/apple/ADHIntegrations/project.yml`
- Create: `packages/apple/ADHIntegrations/Core/` — AuthMethod.swift, ConnectionPart.swift, SyncPart.swift, ModelAccessPart.swift, IntegrationDescriptor.swift, IntegrationDescriptor+GmailMail.swift, IntegrationDescriptor+HubMail.swift, IntegrationDescriptor+All.swift
- Create: `packages/apple/ADHIntegrations/Tests/ADHIntegrationsCoreTests/` — IntegrationDescriptorTests.swift, ProviderCatalogTests.swift, ProviderCatalog.swift (test helper that loads the bundled providers.json)
- Create: `tools/xcgen.py`, `tools/xcgen_test.py`

**Interfaces:**
- Produces (module `ADHIntegrationsCore`):
  - `public enum AuthMethod: String, Sendable, Hashable, Codable, CaseIterable` — cases `oauth`, `oauthInstance = "oauth_instance"`, `plaidLink = "plaid_link"`, `apiKey = "api_key"`, `appPassword = "app_password"`, `githubApp = "github_app"`, `device`.
  - `public struct ConnectionPart: Sendable, Hashable { public let authMethods: [AuthMethod]; public init(authMethods:) }`
  - `public enum SyncPart: String, Sendable, Hashable, Codable { case backend, device }`
  - `public struct ModelAccessPart: Sendable, Hashable { public let mcpTools: [String]; public init(mcpTools:) }`
  - `public struct IntegrationDescriptor: Sendable, Hashable` with exactly the spec's six stored properties and a public memberwise `init(provider:connection:sync:operationalUI:configurationUI:modelAccess:)` (optionals default `nil`, Bools default `false`).
  - `IntegrationDescriptor.gmailMail`, `.hubMail` (values above), `.all: [IntegrationDescriptor]` = `[gmailMail, hubMail]`.
- Produces (tools): `resolve_adhsdk_root(repo_root: Path) -> Path` (absolute), `adhsdk_root_for_project(repo_root: Path, project_dir: Path) -> str` (relative, as above), `main(argv) -> int`. CLI: `python3 tools/xcgen.py` (prints `ADHSDK_ROOT=<value>` then runs `xcodegen generate --spec project.yml` in the project dir with that variable exported, returns xcodegen's exit code). Exits 2 if neither candidate holds the adhsdk Xcode project.

`project.yml`: `name: ADHIntegrations`; options as adhsdk's (`bundleIdPrefix: com.mikefullerton.adhintegrations`, deployment targets macOS/iOS `26.0`, `xcodeVersion: "2640"`); base settings copied from adhsdk's `project.yml:14-38` minus the `-weak_framework AppIntents` linker flag and SwiftLint; `projectReferences: AgenticDeveloperHubSDK: path: ${ADHSDK_ROOT}/packages/apple/AgenticDeveloperHubSDK/AgenticDeveloperHubSDK.xcodeproj`. Targets: `ADHIntegrationsCore` (framework, `supportedDestinations: [macOS, iOS]`, `SDKROOT: auto`, sources `Core`, no dependencies in Phase 1); `ADHIntegrationsCoreTests` (`bundle.unit-test`, macOS, sources `Tests/ADHIntegrationsCoreTests` plus `../../../catalog/providers.json` as a resource, depends on `ADHIntegrationsCore`). Scheme `ADHIntegrationsCore` (build all, test `ADHIntegrationsCoreTests`).

- [ ] **Step 1: Write the tests.** Use the test framework adhsdk's test targets use. `IntegrationDescriptorTests`: `gmailMail` and `hubMail` equal the decided values field by field; `all` has both and no duplicates. `ProviderCatalogTests`: every descriptor in `all` has a `provider` present in `providers.json`; `AuthMethod.allCases` minus `.device`, as raw values in order, equals the catalog's `authMethods`; a helper call `ProviderCatalog.missingProviders(in: [IntegrationDescriptor(provider: "gmial")])` returns `["gmial"]`. `tools/xcgen_test.py`: own-submodule case; sibling case (tmp `consumer/external/{adhintegrations,adhsdk}`); sibling present but without the Xcode project → own submodule; neither → exit 2.
- [ ] **Step 2: Implement** the Swift files, `project.yml`, and `tools/xcgen.py`.
- [ ] **Step 3: Generate and confirm the reference.** `python3 tools/xcgen.py` → exit 0; `grep AgenticDeveloperHubSDK.xcodeproj packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj/project.pbxproj` shows `path = ../../../external/adhsdk/...`, and that path exists from the project dir.
- [ ] **Step 4: Build.** `cc-xcbuild` the `ADHIntegrationsCore` scheme for macOS and for generic iOS. Both succeed. (No test action runs in this phase.)
- [ ] **Step 5: Commit** the listed files; push.

### Task 3: @adh-integrations/core (TypeScript) and the web workspace

**Depends on:** 1b
**Files:**
- Create: `packages/web/package.json`, `packages/web/pnpm-workspace.yaml`, `packages/web/pnpm-lock.yaml`, `packages/web/.npmrc`, `packages/web/tsconfig.base.json`, `packages/web/vitest.setup.ts`, `packages/web/packages/tsup.preset.ts`, `packages/web/packages/vitest.preset.ts`
- Create: `packages/web/packages/core/{package.json,tsconfig.json,tsconfig.build.json,tsup.config.ts,vitest.config.ts}`
- Create: `packages/web/packages/core/src/{index.ts,auth-method.ts,integration-descriptor.ts,descriptors.ts}`
- Create: `packages/web/packages/core/src/__tests__/descriptors.test.ts`, `packages/web/packages/core/src/__tests__/provider-catalog.test.ts`

**Interfaces:**
- Produces (`@adh-integrations/core`, export `.` only, `development` condition → `src/index.ts`):
  - `export const AUTH_METHODS = ['oauth','oauth_instance','plaid_link','api_key','app_password','github_app','device'] as const`; `export type AuthMethod = (typeof AUTH_METHODS)[number]`
  - `export interface IntegrationDescriptor` exactly as the spec's TS block.
  - `export const gmailMail: IntegrationDescriptor`, `export const hubMail: IntegrationDescriptor` (values above; hubMail omits `modelAccess`, sets `operationalUI: false`, `configurationUI: false`), `export const INTEGRATION_DESCRIPTORS: readonly IntegrationDescriptor[]`.
  - `export function missingProviders(descriptors: readonly IntegrationDescriptor[], providerIds: readonly string[]): string[]` (pure; the catalog test and the negative case use it).
- Workspace: `package.json` name `adhintegrations`, `packageManager: pnpm@9.15.9`, scripts `build` (`pnpm -r --workspace-concurrency=1 run build`), `test` (`pnpm -r --if-present run test`), `lint` (`pnpm -r --if-present run lint`); root devDeps `vitest`, `jsdom`, `@testing-library/jest-dom` at adhsdk's ranges. `pnpm-workspace.yaml`: `packages: ['./packages/*']`. `tsconfig.base.json`, `.npmrc`, `vitest.setup.ts` copied from adhsdk `packages/web/`. Presets copied from adhsdk `packages/web/packages/features/`, renamed `integrationTsup` / `integrationVitest`, setup path `../../vitest.setup.ts`, and `external` gains `/^@adh-integrations\//`.

- [ ] **Step 1: Write the tests.** `descriptors.test.ts`: `gmailMail`/`hubMail` deep-equal the decided values; `INTEGRATION_DESCRIPTORS` is `[gmailMail, hubMail]`. `provider-catalog.test.ts`: reads `catalog/providers.json` (repo root, resolved from `import.meta.url`); `missingProviders(INTEGRATION_DESCRIPTORS, ids)` is `[]`; `missingProviders([{ provider: 'gmial' }], ids)` is `['gmial']`; `AUTH_METHODS` without `'device'` equals the catalog's `authMethods`.
- [ ] **Step 2: Implement** the workspace and package.
- [ ] **Step 3: Build.** `cd packages/web && pnpm install && pnpm --filter @adh-integrations/core run build` → `dist/index.js` and `dist/index.d.ts` exist; `pnpm --filter @adh-integrations/core run lint` (tsc --noEmit) passes.
- [ ] **Step 4: Commit** the listed files (lockfile included, `node_modules`/`dist` not); push.

### Task 4: find_consumers.py

**Depends on:** 1a
**Files:**
- Create: `tools/find_consumers.py`, `tools/consumer_names.json`, `tools/find_consumers_test.py`

**Interfaces:**
- `tools/consumer_names.json` — the one old→new mapping:
  ```json
  {
    "swift": {
      "AgenticDeveloperHubSDKIntegrations": "ADHIntegrationsGmail",
      "AgenticDeveloperHubSDKMail": "ADHIntegrationsMail",
      "AgenticDeveloperHubSDKHubMail": "ADHIntegrationsHubMail",
      "AgenticDeveloperHubSDKHubMailBridge": "ADHIntegrationsHubMailBridge"
    },
    "web": {
      "@adh-sdk/integrations": "@adh-integrations/pane",
      "@adh-sdk/hub-mail": "@adh-integrations/hub-mail",
      "@adh-sdk/adh-billing": "@adh-features/billing",
      "@adh-sdk/adh-products": "@adh-features/products",
      "@adh-sdk/adh-site-homes": "@adh-features/site-homes",
      "@adh-sdk/shipr": "@adh-features/shipr"
    },
    "newPrefixes": { "swift": ["ADHIntegrations"], "web": ["@adh-integrations/", "@adh-features/"] },
    "providerRepos": ["adhsdk", "adhintegrations", "adhfeatures"],
    "skipDirs": ["node_modules", ".next", "dist", "build", "DerivedData", "external", ".git"],
    "skipDirSuffixes": ["-deployment"],
    "skipPaths": [".claude/worktrees"]
  }
  ```
- Matching: Swift — in `*.swift`, `^\s*(@testable\s+)?import\s+<Name>\b`; in `project.yml`, `\b<Name>\b` (and for new names `\bADHIntegrations\w*`). Web — in `*.ts,*.tsx,*.js,*.jsx,*.mjs,*.cjs,*.css,package.json`, a quoted literal equal to the name or starting with `<name>/`.
- A repo is a directory holding `.git`; a file belongs to the nearest repo. A repo whose `origin` URL basename (minus `.git`) or, without a remote, directory name is in `providerRepos` is skipped.
- Output (stdout, JSON): `{"root": str, "consumers": [{"repo": str, "old": {"swift": {name: ["rel/path:line", …]}, "web": {…}}, "new": {"swift": {…}, "web": {…}}, "mixed": bool, "warnings": [str]}], "mixed": [repo, …], "warnings": [str]}`; only repos with at least one old or new use appear. Warnings also go to stderr.
- Drift: pins = `git -C <adhintegrations root> rev-parse HEAD:external/adhsdk` and, when `--adhfeatures` (default `~/Development/projects/shared/adhfeatures`) has `external/adhsdk`, its pin too. For each reported consumer, every `external/adhsdk` directory inside it (e.g. `external/adhsdk`, `websites/external/adhsdk`) is checked with `git -C <dir> merge-base --is-ancestor <pin> HEAD`; exit 1 → warning `<repo>: adhsdk at <dir> lacks <pin> (adhintegrations pin); bump it`; any other non-zero → warning that the pin is unknown there.
- Exit codes: 1 if any repo is mixed, else 0. CLI: `python3 tools/find_consumers.py [--root PATH] [--names PATH] [--adhfeatures PATH]`.

- [ ] **Step 1: Write tests** (`tmp_path` fake repos made with `git init`): old Swift import found with `path:line`; `project.yml` target name found; `AgenticDeveloperHubSDKHubMailBridge` does not count as `AgenticDeveloperHubSDKHubMail`; web import and `package.json` key found, `@adh-sdk/integrations-foo` not matched; a repo with both old and new names → `mixed` and exit 1; skipped dirs (`node_modules`, `external`, `.claude/worktrees`, `x-deployment`) not scanned; provider repos skipped; drift warning when the pin is not an ancestor.
- [ ] **Step 2: Implement.**
- [ ] **Step 3: Run once** `python3 tools/find_consumers.py > /private/tmp/claude-501/s/491804157619/scratchpad/consumers.json`; record the exit code, the consumer count and the mixed list.
- [ ] **Step 4: Commit** the three files; push.

### Task 5: repo conventions

**Depends on:** 1a
**Files:**
- Create: `AGENTS.md`, `.abstractr.json`, `.cookr.json`, `cookbook/cookbook.json`, `cookbook/index.json`, `android/README.md`, `windows/README.md`
- Modify: `.claude/CLAUDE.md` (replace the Development types / Layout / Build sections; keep the versionr block byte for byte), `README.md` (one paragraph: what the repo is, pointer to AGENTS.md)

**Interfaces:**
- Layout this task documents: `packages/apple/ADHIntegrations/` (project.yml; `Core/`, `Tests/`), `packages/web/` (pnpm workspace; `packages/core/`), `catalog/`, `tools/` (`xcgen.py`, `sync_catalog.py`, `find_consumers.py`), `cookbook/`, `external/adhsdk`, `android/`, `windows/`, `docs/`.
- Build commands: `git submodule update --init external/adhsdk`; `python3 tools/xcgen.py`; `cc-xcbuild ADHIntegrationsCore` (macOS and iOS); `cd packages/web && pnpm install && pnpm build`; `python3 tools/sync_catalog.py --check`; `python3 tools/find_consumers.py`.
- `.abstractr.json` (adhsdk's shape: `version: 1`, `rules.unmapped_path: warn`, `tiers`): `apple-integrations-core` (`packages/apple/ADHIntegrations/Core/`, shared, `imported_as: ["ADHIntegrationsCore"]`), `apple-project` (`packages/apple/ADHIntegrations/`, not shared: project.yml and tests), `web-integrations-core` (`packages/web/packages/core/`, shared), `web-workspace` (`packages/web/`, not shared), `provider-catalog` (`catalog/`), `repo-tools` (`tools/`), `repo-docs` (`docs/`), `repo-meta` (`.claude/`, `.gitignore`, `.gitmodules`, `AGENTS.md`, `README.md`, `.abstractr.json`, `.cookr.json`, `.versionr.json`, `VERSION`, `android/`, `windows/`), `component-recipes` (`cookbook/`), `vendored-adhsdk` (`external/`, opaque: nothing here is edited, and nothing in it is a component of this repo). All `depends_on: []` in Phase 1.
- Cookbook through cookr only: `cookr adopt -p <worktree> --rdid adhintegrations --root packages/apple/ADHIntegrations/Core:apple:logic:integrations/core --root packages/web/packages/core/src:web:logic:integrations/core --dependency external/adhsdk/cookbook`. Then make `cookbook/cookbook.json` match adhsdk's (format 2, a new UUID, `rdid: adhintegrations`, `name: adhintegrations`, platforms apple, web, android, windows, author, description) and `.cookr.json` carry the `ignore` list (adhsdk's generic globs: `**/__tests__/**`, `**/*.test.ts`, `**/index.ts`, `**/Tests/**`, `**/*.xcodeproj/**`, `**/*.d.ts`, `**/generated/**`) — through cookr commands where one exists; where cookr has none for a field of `cookbook.json`, edit `cookbook.json` (not `.cookr.json`, not `index.json`) and record it in the notes.

- [ ] **Step 1:** Write AGENTS.md mirroring adhsdk's section shape (Purpose, Layout table, Where to look first, Build entry points, Generated files, Conventions) with the rules: platform folders are build roots and the root has no `package.json`; `project.yml` is the source of truth, run xcodegen through `tools/xcgen.py`; generated code is not committed (catalog is committed content); scripts are Python.
- [ ] **Step 2:** Write `.abstractr.json`; run `abstractr map` → every tier listed, no error.
- [ ] **Step 3:** Run `cookr adopt` as above; `cookr validate -p <worktree>` → no error.
- [ ] **Step 4:** Write `.claude/CLAUDE.md`, `README.md`, `android/README.md`, `windows/README.md` (each platform README: slot reserved, no code yet, link to the spec).
- [ ] **Step 5: Commit** the listed files; push.

### Task 6: recipes for the core types and descriptors

**Depends on:** 2, 3, 5
**Files:**
- Create (through cookr only): `cookbook/integrations/core/` (recipe source folders for the shared abstraction and the two descriptors, gmail-mail and hub-mail), `cookbook/index.json` (cookr-written)

**Interfaces:**
- Consumes: the Swift and TS core files from Tasks 2 and 3, and the cookbook and roots from Task 5.

- [ ] **Step 1:** `cookr inventory -p <worktree> --tier integrations/core` and `cookr coverage --tier integrations/core` list the Swift and TS core files.
- [ ] **Step 2:** Follow the cookr skill's extraction workflow (`cookr prompt extract --tier integrations/core --out-dir <scratchpad>/cookr-briefs --json`, one writer per brief, `cookr update`, `cookr implements` for both platforms' paths, `cookr validate`, rerun until `write` is empty, verify pass). Recipe links to adhsdk recipes go through the dependency as `cookbook:<uuid>` links only where a real relation exists.
- [ ] **Step 3:** `cookr validate -p <worktree>` → no error; `cookr coverage --tier integrations/core` shows each recipe and its problems (report `NEEDS REVIEW` markers as-is).
- [ ] **Step 4: Commit** `cookbook/`; push.
