# adh-split Phase 6 — Apple Consumers Move Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every Apple consumer builds against `ADHIntegrations…`, and no consumer project names an integrations target in adhsdk (checklist `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 6, lines 82-94).

**Architecture:**
- adhintegrations: `tools/xcgen.py` gains `--adhsdk-root PATH`, with tests. The hub-api diff against adhsdk is recorded; nothing is synced.
- temporaltoolkit: `TemporalDesktop` repoints to the app's `external/adhintegrations` (`ADHIntegrationsMail`, `ADHIntegrationsGmail`, `ADHIntegrationsGmailUI`), drops `AgenticDeveloperHubSDKMacOS`, and deletes `EmailTouchViewControllers.swift`.
- temporalapp: gains `external/adhintegrations`, advances `external/temporaltoolkit` and `external/adhsdk` together, repoints `apple/Temporal/project.yml` and 17 Swift files, and `install` runs xcgen first.
- olyloapp: gains `external/adhintegrations`; `generate_projects.py` runs xcgen with `--adhsdk-root` at the persona toolkit's adhsdk; `OlyloTools` repoints.
- adkitchen, stenographer, adh-daemon, monitr: drop their explicit adhsdk Integrations/Mail entries, and their app targets take adhsdk's `embed_transitive_frameworks.py` step.
- roosterapp: one comment reworded.

**Tech Stack:** XcodeGen `project.yml`, Swift, Python 3 (`unittest`), git submodules, `cc-xcbuild`, `find_consumers.py`.

**Design:** `docs/superpowers/specs/2026-12-03-adh-split-phase-6-design.md`

## Global Constraints

- **Worktrees.** In each repo a task touches, run `proj wt create adh-split-phase-6` from that repo's main checkout and work only in the path it prints. Each repo merges on its own via `proj wt merge`, in the order under "Merge order".
- **Build only.** No tests run and no code review in this phase; Phase 9 runs the tests. Tests are written. Builds and generators do run.
- **Read-only elsewhere.** adhsdk, agenticpersonatoolkit and every repo's nested `external/` checkouts are not edited. An adhsdk change a build needs is reported in the notes, not made.
- **Recipes.** No recipe file changes except through `cookr`. Run `cookr status` in every repo with a `.cookr.json` before its last commit.
- **Tiers.** Never set `CC_ALLOW_ABSTRACTR`. Run `abstractr check <file>` on every changed source file and `abstractr check <file> --new` on every new one; fix what it refuses.
- **Scripts are Python.** No shell scripts.
- **Git.** Plain, separate commands, never chained. `git add <new paths>`, then `git commit --only <paths> -F <scratch file>`; the message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Push after each task. Never `git add -A`, `.` or `commit -a`. Submodules: `git submodule update --init <path>`, never `--recursive`.
- **Never bump a version.** `proj wt merge` bumps what versionr owns. temporalapp's own pre-commit hook bumps revisions; let it, and commit what it stages.
- **Shorthands.** `AI` = `~/Development/projects/shared/adhintegrations`; `TT` = temporaltoolkit, `TA` = temporalapp, `OA` = olyloapp; `<wt>` = the path `proj wt create` printed in the repo in question. `SDK/X` = `AgenticDeveloperHubSDK/AgenticDeveloperHubSDKX`, `ADH/Y` = `ADHIntegrations/ADHIntegrationsY`. `TRANSITIVE` = the `EmbedTransitiveFrameworks` targetTemplate copied from roosterapp `Apple/Rooster/project.yml:83-93`, with the script path rewritten to that repo's `external/adhsdk/tools/apple/embed_transitive_frameworks.py`.

## Waves

As `playbook_waves.py` computes them from the **Depends on** lines:

| Wave | Tasks | Notes |
|---|---|---|
| 1 | 1, 2, 5, 6, 7, 8, 9 | adhintegrations, temporaltoolkit and the five link-only repos are independent |
| 2 | 3, 4 | temporalapp needs temporaltoolkit's branch; olyloapp needs xcgen's `--adhsdk-root` |
| 3 | 10 | `find_consumers.py` over every branch, then over main after the merges |
| 4 | 11 | notes and checklist |

## Merge order

1. adhintegrations (Task 1).
2. adkitchen, stenographer, roosterapp, adh-daemon, monitr (Tasks 5-9), any order, any time after their builds pass.
3. temporaltoolkit (Task 2), then temporalapp (Task 3) right after, once Open question 1 is answered. Before temporalapp merges, its `external/temporaltoolkit` is moved to temporaltoolkit main and `external/adhintegrations` to adhintegrations main, and the build is repeated.
4. olyloapp (Task 4), with `external/adhintegrations` moved to adhintegrations main and the build repeated.
5. Task 10's final run and Task 11 on adhintegrations.

---

### Task 1: adhintegrations: worktree, hub-api diff, `xcgen.py --adhsdk-root`

**Depends on:** none

**Files:**
- Modify: `tools/xcgen.py`
- Modify: `tools/xcgen_test.py`

- [ ] **Step 1:** In `AI`, `proj wt create adh-split-phase-6`. Record the printed path. Run `git submodule update --init external/adhsdk` there and confirm it is at `ad3655a3e` (`git -C external/adhsdk rev-parse HEAD`).
- [ ] **Step 2: hub-api baseline.** Run `diff -r ~/Development/projects/shared/adhsdk/packages/web/packages/data/src/integrations <wt>/packages/web/packages/hub-api/src` and `git -C ~/Development/projects/shared/adhsdk log --oneline 5f0f2132a..origin/main -- packages/web/packages/data/src/integrations packages/web/packages/data/src/__tests__/v1-fetch.ts`. Expected: the diff shows only the import lines in `integrations.ts` (21-22) and the tests' import paths; the log is empty. Save both outputs to the scratchpad for Task 11. If the log is not empty, port the change into hub-api with the same import rewrite and add it to this task's commit.
- [ ] **Step 3: `--adhsdk-root`.** In `tools/xcgen.py`, add an `argparse` option `--adhsdk-root PATH`. When given, `resolve_adhsdk_root` takes `Path(PATH).resolve()` (relative to the current directory) as the only candidate, checks it holds every `${ADHSDK_ROOT}/` path `project.yml` references, and exits 2 with the existing missing-path message when it does not. Without the flag, the sibling-then-own order (lines 102-119) is unchanged. `ADHSDK_ROOT` stays relative to the project directory, as now. Update the module docstring with one paragraph on when a consumer needs the flag (its adhsdk is neither a sibling nor adhintegrations' own).
- [ ] **Step 4: tests.** In `tools/xcgen_test.py`, add cases with temporary directory trees, beside the existing ones:
  - `--adhsdk-root` at a full fake checkout gives the expected relative `ADHSDK_ROOT` and ignores a valid sibling `../adhsdk`;
  - `--adhsdk-root` at a checkout missing one referenced path exits 2 and names it;
  - a relative `--adhsdk-root` resolves against the current directory (`os.chdir` in the test, restored in `tearDown`);
  - without the flag, the existing sibling cases still describe the behaviour (no edit to them).
- [ ] **Step 5: build check.** `python3 -m py_compile tools/xcgen.py tools/xcgen_test.py`. `python3 tools/xcgen.py` exits 0 and prints `ADHSDK_ROOT=../../../external/adhsdk`. `python3 tools/xcgen.py --adhsdk-root external/adhsdk` prints the same. `cc-xcbuild ADHIntegrationsCore` succeeds.
- [ ] **Step 6:** `abstractr check tools/xcgen.py`. Commit `tools/xcgen.py tools/xcgen_test.py` ("xcgen: --adhsdk-root for consumers whose adhsdk is elsewhere"). Push.

### Task 2: temporaltoolkit: TemporalDesktop moves to adhintegrations

**Depends on:** none

**Files:**
- Modify: `packages/apple/TemporalDesktop/project.yml`
- Modify: `packages/apple/TemporalDesktop/TemporalDesktop.xcodeproj/project.pbxproj` (written in Task 3, Step 5)
- Modify: `packages/apple/TemporalDesktop/Sources/DesktopApps/Email/EmailApp.swift`
- Delete: `packages/apple/TemporalDesktop/Sources/DesktopApps/Email/EmailTouchViewControllers.swift`
- Modify: `packages/apple/TemporalDesktop/Sources/DesktopApps/DesktopApps.swift`
- Modify: `packages/apple/TemporalDesktop/Tests/TemporalDesktopAppsTests/EmailAppTests.swift`
- Modify: `packages/apple/TemporalDesktop/Tests/TemporalDesktopAppsTests/ScriptedMail.swift`
- Modify (cookr): `cookbook/desktop/apps/email/email-app/platform-notes.md`
- Modify: `.abstractr.json`

- [ ] **Step 1:** In temporaltoolkit, `proj wt create adh-split-phase-6`. All paths below are under `<wt>/packages/apple/TemporalDesktop`.
- [ ] **Step 2: project.yml.** Beside the `AgenticDeveloperHubSDK` projectReference (19-29), add `ADHIntegrations: path: ../../../../../external/adhintegrations/packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj`, with a comment: it climbs to the consuming app's checkout for the same reason as adhsdk, and the app generates it with adhintegrations' `tools/xcgen.py`. Then:
  - `TemporalDesktopApps-macOS`: 105 `SDK/Mail` → `ADH/Mail`; 107 `SDK/MacOS` → `ADHIntegrations/ADHIntegrationsGmailUI-macOS`; 109 `SDK/Integrations` → `ADH/Gmail`. Keep `embed: false`.
  - `TemporalDesktopApps-iOS`: 128 `SDK/Mail` → `ADH/Mail`; add `ADHIntegrations/ADHIntegrationsGmailUI-iOS`, `embed: false`.
  - `TemporalDesktopAppsTests`: 146 → `ADHIntegrations/ADHIntegrationsGmailUI-macOS`, 147 → `ADH/Gmail`, 154 → `ADH/Mail`.
  - Reword any comment in the file naming an old module.
- [ ] **Step 3: EmailApp.swift.** Imports (1-11) become: under `#if os(macOS)`: `AppKit`, `AgenticDeveloperHubSDKCoreUI`, `ADHIntegrationsGmail`, `ADHIntegrationsGmailUI`; under `#else`: `UIKit`, `ADHIntegrationsGmailUI`; then `Foundation`, `ADHIntegrationsMail`, `TemporalDesktop`. `AgenticDeveloperHubSDKMacOS` is no longer imported, so `MailBrowserViewController`, `IntegrationsSettingsPanel` and `EmailTouchAccountsViewController` resolve to `ADHIntegrationsGmailUI` unqualified. No other line changes.
- [ ] **Step 4:** `git rm Sources/DesktopApps/Email/EmailTouchViewControllers.swift`. Then grep `Sources` and `Tests` for `EmailTouchLoadState`, `EmailTouchListViewController`, `EmailTouchMessagesViewController`, `EmailTouchMessageViewController`: every remaining use is in a file that imports `ADHIntegrationsGmailUI`.
- [ ] **Step 5:** `DesktopApps.swift:1` `import AgenticDeveloperHubSDKMail` → `import ADHIntegrationsMail`.
- [ ] **Step 6: tests.** `EmailAppTests.swift`: replace the `AgenticDeveloperHubSDKMacOS` (4) and `AgenticDeveloperHubSDKIntegrations` (6) imports with `ADHIntegrationsGmailUI` and `ADHIntegrationsMail`; keep the `is MailBrowserViewController` / `is IntegrationsSettingsPanel` checks (36-41). Add:
  ```swift
  func test_email_viewsComeFromADHIntegrations() {
      // Built as test_email_contentIsMailBrowser_andSettingsIsIntegrationsPanel builds them.
      XCTAssertTrue(String(reflecting: type(of: content)).hasPrefix("ADHIntegrationsGmailUI."))
      XCTAssertTrue(String(reflecting: type(of: settings)).hasPrefix("ADHIntegrationsGmailUI."))
  }
  ```
  using the same setup as the existing test. `ScriptedMail.swift:2` → `import ADHIntegrationsMail`.
- [ ] **Step 7: recipe and tier.** `platform-notes.md:5` names `EmailTouchViewControllers.swift`; change it through `cookr` to say the iOS screens are adhintegrations' `ADHIntegrationsGmailUI` views. In `.abstractr.json`, the `apple-temporal-desktop` tier's `holds` text (55-59): "Mail, MacOS and Integrations frameworks" → "adhsdk's core frameworks, and adhintegrations' Mail, Gmail and GmailUI through the app's `external/adhintegrations`". Run `cookr status` and `abstractr check` on each changed Swift file.
- [ ] **Step 8:** Commit everything except `project.pbxproj` ("TemporalDesktop: mail and Gmail views from adhintegrations"). Push. The pbxproj and the build come in Task 3, which commits the regenerated pbxproj here.

### Task 3: temporalapp: submodule, pointers, project, imports

**Depends on:** 2

**Files:**
- Modify: `.gitmodules`; add submodule `external/adhintegrations`; move `external/temporaltoolkit`, `external/adhsdk`
- Modify: `apple/Temporal/project.yml`
- Modify: the 17 Swift files under `apple/Temporal/` listed in design "What exists today", plus `App/Sources/Desktop/DesktopWindowController.swift` and `App/Sources/Mail/MailWindowController.swift`
- Modify: `install`, `install_test.py`
- Create: `apple/Temporal/App/Tests/IntegrationsModuleTests.swift`, `tools/adhintegrations/test_one_adhsdk.py`
- Modify (cookr): `cookbook/ios-app/hub-mail.md`, `cookbook/ios-app/hub-mail/platform-notes.md`, `cookbook/app/daemon-control.md`, `cookbook/app/daemon-control/platform-notes.md`, `cookbook/app/mail/hub-mail.md`, `cookbook/app/mail/hub-mail/platform-notes.md`

- [ ] **Step 1:** In temporalapp, `proj wt create adh-split-phase-6`. In `<wt>`: `git submodule update --init external/adhsdk external/temporaltoolkit external/agenticdaemon external/roosterapp`.
- [ ] **Step 2: add adhintegrations.** `git submodule add <adhintegrations origin URL, from git -C AI remote get-url origin> external/adhintegrations`. Check out Task 1's branch `adh-split-phase-6` in it (main once Task 1 merges). Do not init its nested adhsdk.
- [ ] **Step 3: move the pointers together.** In `external/temporaltoolkit`, fetch and check out Task 2's branch `adh-split-phase-6`, then `git submodule update --init packages/web/external/adhsdk` there; it must be `ad3655a3e`. In `external/adhsdk`, fetch and check out `ad3655a3e`. Read `tools/avatar/sync.py`; if it moves these pointers, use it instead of plain git. Record the adhsdk jump (`git -C external/adhsdk rev-list --count 67e3c7089..ad3655a3e`, expected 231).
- [ ] **Step 4: generate ADHIntegrations.** `python3 external/adhintegrations/tools/xcgen.py` exits 0 and prints `ADHSDK_ROOT=../../../../adhsdk`. If it exits 2 for a missing shared package, run the install command it prints (writes only `~/Library/Developer/SharedPackages`).
- [ ] **Step 5: regenerate TemporalDesktop.** `xcodegen generate` in `external/temporaltoolkit/packages/apple/TemporalDesktop`. Check `git -C external/temporaltoolkit diff` names no `/Users/` path. Copy `TemporalDesktop.xcodeproj/project.pbxproj` into Task 2's worktree, commit it there ("TemporalDesktop: regenerate for adhintegrations") and push; then `git -C external/temporaltoolkit` fetch and check out that commit.
- [ ] **Step 6: project.yml.** In `apple/Temporal/project.yml`:
  - projectReferences: `ADHIntegrations: path: ../../external/adhintegrations/packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj`, with a comment that `install` generates it through xcgen;
  - `AppTests`: 211 → `ADH/Gmail`, 216 → `ADH/HubMailBridge`, 217 → `ADH/HubMail`; add `ADHIntegrations/ADHIntegrationsGmailUI-macOS`;
  - `temporald`: 269 → `ADH/Gmail` (embed); add `ADH/Mail` (embed);
  - `temporal-cli`: 324 → `ADH/Gmail` (embed); add `ADH/Mail` (embed);
  - `Temporal`: 517-533 → `ADH/Gmail`, `ADH/HubMailBridge`, `ADH/Mail`, `ADH/HubMail`, plus `ADHIntegrations/ADHIntegrationsGmailUI-macOS`, each `embed: true, codeSign: true`; reword their comments; add `TRANSITIVE` to the target (`templates:`), with the template defined once at the top level;
  - `Temporal-iOS`: 650 → `ADH/Mail`, 653 → `ADH/HubMailBridge`, 656 → `ADH/HubMail`;
  - reword every other comment naming an old module (`grep -n "AgenticDeveloperHubSDK\(Integrations\|Mail\|HubMail\|HubMailBridge\)" project.yml` prints nothing afterwards).
- [ ] **Step 7: Swift imports.** `AgenticDeveloperHubSDKHubMailBridge` → `ADHIntegrationsHubMailBridge` in its 7 files; `AgenticDeveloperHubSDKIntegrations` → `ADHIntegrationsGmail` in its 13 files (list in the design). Then add `import ADHIntegrationsGmailUI` and qualify each use as `ADHIntegrationsGmailUI.IntegrationsSettingsPanel` / `ADHIntegrationsGmailUI.MailBrowserViewController` in `DesktopWindowController.swift`, `AppSettingsWindow.swift`, `MailWindowController.swift` and `MyStuffPanes.swift`, which keep `AgenticDeveloperHubSDKMacOS` for other types.
- [ ] **Step 8: install.** In `install` `build_release()`, before `xcodegen generate` (191), run `python3 external/adhintegrations/tools/xcgen.py` from the repo root through the same `run` helper, failing the install when it fails. In `install_test.py`, add a case with `run` patched: the xcgen call comes before the `xcodegen generate` call.
- [ ] **Step 9: new tests.**
  - `App/Tests/IntegrationsModuleTests.swift` (in `AppTests`): `XCTAssertEqual(String(reflecting: MailClient.self), "ADHIntegrationsMail.MailClient")`, and the settings window's integrations panel is an `ADHIntegrationsGmailUI.IntegrationsSettingsPanel` (built as `AppSettingsWindow`'s existing tests build it).
  - `tools/adhintegrations/test_one_adhsdk.py` (`unittest`): every `AgenticDeveloperHubSDK.xcodeproj` path in `apple/Temporal/project.yml` and `external/temporaltoolkit/packages/apple/TemporalDesktop/project.yml`, resolved from its own file, is under `<repo>/external/adhsdk`; both files' `ADHIntegrations.xcodeproj` resolves under `<repo>/external/adhintegrations`; `xcgen.resolve_adhsdk_root`, loaded with `importlib` from `external/adhintegrations/tools/xcgen.py`, picks `<repo>/external/adhsdk`. `skipTest` with a reason when a submodule is not checked out. Make sure `pytest.ini`'s `testpaths` reaches it.
- [ ] **Step 10: recipes.** Change the six recipe files through `cookr` to name the new modules. `cookr status`.
- [ ] **Step 11: build.** From the repo root, `python3 external/adhintegrations/tools/xcgen.py`, then `xcodegen generate` in `apple/Temporal`; from `apple/`, `cc-xcbuild BuildAll` and `cc-xcbuild Temporal-iOS`. `python3 -m py_compile install_test.py tools/adhintegrations/test_one_adhsdk.py` and `python3 -c "import ast; ast.parse(open('install').read())"`. A break from the adhsdk jump is fixed here and written down for Task 11; an adhsdk change it needs stops the task and is reported.
- [ ] **Step 12: UI check.** `grep -rlE "\b(MailBrowserViewController|MailBrowserModel|IntegrationsSettingsPanel)\b" --include='*.swift' apple external/temporaltoolkit/packages/apple/TemporalDesktop/Sources`: every file listed imports `ADHIntegrationsGmailUI` (comments in `DaemonXPCProtocol.swift` aside).
- [ ] **Step 13:** `abstractr check` each changed Swift and Python file, `--new` on the two new ones. Commit in two parts: the submodule and pointer moves (`.gitmodules external/adhintegrations external/temporaltoolkit external/adhsdk`), then the rest. Let the versionr pre-commit hook stage its bumps. Push.

### Task 4: olyloapp: submodule, generator, OlyloTools

**Depends on:** 1

**Files:**
- Modify: `.gitmodules`; add submodule `external/adhintegrations`
- Modify: `apple/project.yml`
- Modify: `apple/OlyloTools/Sources/LiveHubMailClient.swift`, `apple/OlyloTools/Sources/MailTools.swift`, `apple/OlyloTools/Sources/OlyloTools.swift`, `apple/OlyloTools/Tests/Fakes.swift`, `apple/OlyloTools/Tests/OlyloToolsTests.swift`
- Modify: `tools/generate_projects.py`, `tools/tests/test_generate_projects.py`
- Modify: `.abstractr.json`

- [ ] **Step 1:** In olyloapp, `proj wt create adh-split-phase-6`. In `<wt>`, `git submodule update --init external/agenticpersonatoolkit external/temporaltoolkit`, and in the persona toolkit `git submodule update --init external/adhsdk` (plus whatever its generator already needs).
- [ ] **Step 2:** `git submodule add <adhintegrations origin URL> external/adhintegrations`; check out Task 1's branch (main once it merges). Do not init its nested adhsdk.
- [ ] **Step 3: generator.** In `tools/generate_projects.py` `commands()` (28-33), put first `[python, "external/adhintegrations/tools/xcgen.py", "--adhsdk-root", "external/agenticpersonatoolkit/external/adhsdk"]`, run from `REPO` like the other steps; a missing `external/adhintegrations/tools/xcgen.py` is the same kind of error as a missing toolkit generator. Add a docstring line on why (one adhsdk per build). In `tools/tests/test_generate_projects.py`: the xcgen step is first and carries `--adhsdk-root external/agenticpersonatoolkit/external/adhsdk`; the dry run prints three steps; a missing adhintegrations checkout errors.
- [ ] **Step 4: project.yml.** Add `ADHIntegrations: path: ../external/adhintegrations/packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj` to projectReferences with a comment. `OlyloTools` 124 → `ADH/Mail`, 129 → `ADH/HubMailBridge`, 131 → `ADH/HubMail`; `OlyloToolsTests` 154 → `ADH/Mail`; all keep `embed: false`. Reword comments naming old modules.
- [ ] **Step 5: Swift.** `LiveHubMailClient.swift:4-6` → `ADHIntegrationsHubMail`, `ADHIntegrationsHubMailBridge`, `ADHIntegrationsMail`; `MailTools.swift:2`, `OlyloTools.swift:2`, `Fakes.swift:2`, `OlyloToolsTests.swift:2` → `ADHIntegrationsMail`. Add to `OlyloToolsTests.swift`: `XCTAssertEqual(String(reflecting: MailClient.self), "ADHIntegrationsMail.MailClient")`.
- [ ] **Step 6: tier.** `.abstractr.json:21`: "adhsdk Mail, HubMailBridge" → "adhintegrations Mail, HubMail and HubMailBridge" (keeping Activity and Database as adhsdk's).
- [ ] **Step 7: build.** `python3 tools/generate_projects.py` exits 0 (xcgen prints an `ADHSDK_ROOT` under `external/agenticpersonatoolkit/external/adhsdk`). From `apple/`: `cc-xcbuild OlyloTools`, `cc-xcbuild olylod`, `cc-xcbuild OlyloApp`. `python3 -m py_compile tools/generate_projects.py tools/tests/test_generate_projects.py`.
- [ ] **Step 8:** `abstractr check` each changed file. Commit the submodule add, then the rest. Push.

### Task 5: adkitchen: transitive embed replaces the explicit entries

**Depends on:** none

**Files:**
- Modify: `App/project.yml`

- [ ] **Step 1:** In adkitchen, `proj wt create adh-split-phase-6`; `git submodule update --init` the submodules `scripts/dev.py build` needs (not `--recursive`).
- [ ] **Step 2:** Define `TRANSITIVE` once (`targetTemplates:`). In each of `App` (172), `ADTerminal` (424), `ADNotes` (592), `ADGit` (758), `ADBrowser` (924): delete the Integrations and Mail entries with their comments (278-285, 509-516, 676-683, 846-853, 1007-1014) and add the template.
- [ ] **Step 3:** Reword the `AppAuth` comment (91) without the old module name: "Linked beneath AgenticDeveloperHubSDKMacOS until adh-split Phase 8; no app source imports it." The package stays.
- [ ] **Step 4:** `grep -nE "AgenticDeveloperHubSDK(Integrations|Mail|HubMail|HubMailBridge)\b" App/project.yml` prints nothing. `python3 scripts/dev.py build` succeeds, and each built app's `Contents/Frameworks` holds `AgenticDeveloperHubSDKIntegrations.framework` and `AgenticDeveloperHubSDKMail.framework`.
- [ ] **Step 5:** Commit `App/project.yml` ("Embed adhsdk's integration frameworks transitively instead of by name"). Push.

### Task 6: stenographer

**Depends on:** none

**Files:**
- Modify: `Apple/Stenographer/project.yml`

- [ ] **Step 1:** In stenographer, `proj wt create adh-split-phase-6`; `git submodule update --init external/adhsdk` (and what the build needs).
- [ ] **Step 2:** In target `Stenographer` (221), delete 296-300 (Integrations, the comment, Mail) and add `TRANSITIVE`.
- [ ] **Step 3:** The grep from Task 5 Step 4 prints nothing for this file. `xcodegen generate` in `Apple/Stenographer`, then `cc-xcbuild Stenographer`; the app's `Contents/Frameworks` holds both adhsdk frameworks.
- [ ] **Step 4:** Commit and push.

### Task 7: roosterapp: comment only

**Depends on:** none

**Files:**
- Modify: `Apple/Rooster/project.yml`

- [ ] **Step 1:** In roosterapp, `proj wt create adh-split-phase-6`.
- [ ] **Step 2:** Reword the comment at 75-77 so its examples are frameworks it already names that are not integration modules (`ADHSharedRuntime`, `OrderedCollections`, `KeyboardShortcuts`). No other line changes.
- [ ] **Step 3:** The Task 5 grep prints nothing. `xcodegen generate` in `Apple/Rooster` succeeds.
- [ ] **Step 4:** Commit and push.

### Task 8: adh-daemon

**Depends on:** none

**Files:**
- Modify: `apple/ADHDaemon/project.yml`

- [ ] **Step 1:** In adh-daemon, `proj wt create adh-split-phase-6`; init the submodules its build needs.
- [ ] **Step 2:** In `TestClient Config`, delete 683-690, change the comment at 676-678 to drop "Integrations (which loads Mail)", and add `TRANSITIVE`.
- [ ] **Step 3:** The Task 5 grep prints nothing. `xcodegen generate` in `apple/ADHDaemon`, then `cc-xcbuild "TestClient Config"`; its `Contents/Frameworks` holds both adhsdk frameworks.
- [ ] **Step 4:** Commit and push.

### Task 9: monitr

**Depends on:** none

**Files:**
- Modify: `Apple/Monitr/project.yml`

- [ ] **Step 1:** In monitr, `proj wt create adh-split-phase-6`; init the submodules its build needs.
- [ ] **Step 2:** In target `Monitr` (62), delete 88 and add `TRANSITIVE`; keep the comment at 73 accurate for what remains in the list.
- [ ] **Step 3:** The Task 5 grep prints nothing. `xcodegen generate` in `Apple/Monitr`, then `cc-xcbuild Monitr`; its `Contents/Frameworks` holds both adhsdk frameworks.
- [ ] **Step 4:** Commit and push.

### Task 10: `find_consumers.py` proof

**Depends on:** 1, 2, 3, 4, 5, 6, 7, 8, 9

**Files:** none (outputs to the scratchpad for Task 11)

- [ ] **Step 1: per branch.** From Task 1's worktree, for each of the eight consumer worktrees: `python3 tools/find_consumers.py --root <consumer wt>`. Expected: no `old.swift` entry; `mixed` is `[]`; temporalapp's and olyloapp's reports show `new.swift`. Save each JSON.
- [ ] **Step 2: after the merges** (Merge order steps 1-4 done): `python3 tools/find_consumers.py` from adhintegrations main. Expected: exit 0; `mixed` is `[]`; no consumer has `old.swift`; adh-daemon, adkitchen, roosterapp, stenographer and monitr are absent; temporalapp and olyloapp show `new.swift` only, temporaltoolkit `new.swift` and `new.web`; the web consumers' `old.web` entries are unchanged (Phase 7); temporalapp's drift warning is gone. Save the JSON and stderr.

### Task 11: notes and checklist

**Depends on:** 10

**Files:**
- Modify: `docs/superpowers/plans/2026-12-03-adh-split-notes.md`
- Modify: `docs/superpowers/plans/2026-12-03-adh-split.md`

- [ ] **Step 1:** In adhintegrations (Task 1's worktree, or a fresh `proj wt create adh-split-phase-6-notes` if Task 1 has merged), add a "Phase 6" section to `2026-12-03-adh-split-notes.md`: each repo's branch, merge commit and pins (temporalapp's `external/adhintegrations`, `external/temporaltoolkit` and `external/adhsdk`; olyloapp's `external/adhintegrations`); the hub-api diff result; the adhsdk jump and anything it broke; any "implemented in both" launch log; the answer to Open question 1; and the two `find_consumers.py` results.
- [ ] **Step 2:** In `2026-12-03-adh-split.md`, mark the Phase 6 items (87-94) done and copy the design's 💡 lines into the checklist's assumptions. Commit both files ("adh-split Phase 6: notes and checklist") and push.
