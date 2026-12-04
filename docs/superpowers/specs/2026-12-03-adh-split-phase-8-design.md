# adh-split Phase 8: adhsdk cleanup

**Parent:** `docs/superpowers/specs/2026-12-03-three-repo-split-design.md`
**Checklist:** `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 8 (lines 125-135)
**Depends on:** Phase 6 (Apple consumers move), Phase 7 (web consumers move)
**Plan:** `docs/superpowers/plans/2026-12-03-adh-split-phase-8.md`

## Goal

adhsdk holds none of the code or recipes that moved to adhintegrations and adhfeatures, and its macOS framework links no integrations target. When this phase is done:

- no adhsdk target, scheme, aggregate entry, package, tier, versionr product, cookr root or recipe names a moved module;
- `tools/apple/aggregate_targets.py` exits 0;
- the three aggregate schemes build;
- `cookr validate` and `cookr check` pass;
- `abstractr check` passes.

All facts below were read from adhsdk main at `45aba24c92a7b5bf512714e753f9f10591869269` (`git -C ~/Development/projects/shared/adhsdk rev-parse HEAD`, equal to `origin/main`). Line numbers refer to that commit.

## What moved (from the Phase 2, 3 and 5 designs)

| Old adhsdk name | Where it is in adhsdk | New home |
|---|---|---|
| `AgenticDeveloperHubSDKIntegrations` (+ Tests) | `packages/apple/AgenticDeveloperHubSDK/Integrations/` | adhintegrations `ADHIntegrationsGmail` and peers |
| `AgenticDeveloperHubSDKMail` | `…/Mail/` | adhintegrations `ADHIntegrationsMail` |
| `AgenticDeveloperHubSDKHubMail` (+ Tests) | `…/HubMail/` | adhintegrations `ADHIntegrationsHubMail` |
| `AgenticDeveloperHubSDKHubMailBridge` (+ Tests) | `…/HubMailBridge/` | adhintegrations `ADHIntegrationsHubMailBridge` |
| macOS integrations UI (8 files) | `…/macOS/Features/Integrations/` | adhintegrations `ADHIntegrationsMailUI` / settings UI |
| `@adh-sdk/integrations` | `packages/web/packages/features/integrations` | `@adh-integrations/integrations` |
| `@adh-sdk/hub-mail` | `packages/web/packages/hub-mail` | `@adh-integrations/hub-mail` |
| `@adh-sdk/data/integrations` | `packages/web/packages/data/src/integrations/` | adhintegrations `hub-api` |
| `@adh-sdk/adh-billing`, `@adh-sdk/adh-products`, `@adh-sdk/shipr` | `packages/web/packages/features/{adh-billing,adh-products,shipr}` | `@adh-features/billing`, `@adh-features/products`, `@adh-features/shipr` |
| `@adh-sdk/adh-site-homes` | `packages/web/packages/adh-site-homes` | `@adh-features/site-homes` |
| recipes `integrations/**` and `adh/hub/integrations` | `cookbook/integrations/`, `cookbook/adh/hub/integrations{,.md}` | adhintegrations' cookbook, same UUIDs |

The `oauth-state` test moved too. adhintegrations has its copy at `packages/web/packages/hub-api/src/__tests__/oauth-state.test.ts`. adhsdk's own copy at `packages/web/packages/data/src/__tests__/oauth-state.test.ts:10` imports `../integrations/integrations`, so it is deleted along with that folder.

## Entry gate

Phase 8 starts only when nothing outside adhsdk still uses a moved name. The gate is `tools/find_consumers.py`, run from this repo, plus three greps the scanner does not cover.

What the gate reports today (`python3 tools/find_consumers.py`, exit 1, output saved during design):

- `mixed`: `shared/temporaltoolkit`.
- 17 repos still use old names on main:
  - adh-daemon (`Integrations`, `Mail`, e.g. `apple/ADHDaemon/project.yml:569`);
  - adkitchen (`Integrations`);
  - roosterapp (`Integrations`, `Mail`);
  - temporalapp (`HubMail`, `HubMailBridge`, `Integrations`, `Mail`);
  - temporaltoolkit (`Integrations`, `Mail`);
  - the 12 websites adcommunity, adcookbook, addocs, adhmarketing, adhplaceholders, adhub, adregistry, adresearch, adteam, adtoolkit, shipr and whatsnow (`hub-mail` and the moved web packages).

These are the Phase 6 and Phase 7 branches that have not merged yet. The gate passes once they merge.

The scanner matches module and package names, not Swift type names or subpath imports. So the gate adds:

1. `rg -l 'MailBrowserViewController|IntegrationsSettingsPanel|GmailSettingsView|GmailSettingsModel|MailBrowserModel' ~/Development/projects --glob '*.swift' --glob '!**/adhsdk/**' --glob '!**/adhintegrations/**'` must find nothing that imports an adhsdk module. On main today it hits temporaltoolkit `EmailApp.swift:43,67,97` and `EmailAppTests.swift`, and temporalapp `MyStuffPanes.swift`, `DesktopWindowController.swift`, `MailWindowController.swift` and `AppSettingsWindow.swift`. Phase 6 moves all of these.
2. `rg -l "@adh-sdk/data/integrations" ~/Development/projects --glob '!**/docs/**'` finds only adhsdk's own `features/integrations`.
3. The cross-cookbook link scan below (see Recipes) lists every link to a moved UUID through adhsdk's cookbook ID `eb43aec5-c57d-48c2-acc5-f3ebae99aec1`.

`~/Development/projects/apps/temporalapp-mail-cli-adhsdk` is a clone of adhsdk on branch `mail-cli-improvements` (8a98a2b3b). It provides the moved code rather than consuming it, so the gate ignores it.

## The Gmail question

**Decided (2026-12-04), by neither option below.** Temporal stays on adhsdk's own integrations, untouched on main, until everything else has landed, this phase's adhsdk cleanup included. Then temporaltoolkit, temporalapp and whatsnowwebsite switch to adhintegrations and the cleaned adhsdk together, Gmail is checked working, and they merge (plan Task 10); the guard goes after (Task 8). Gmail stops only during the cutover install. The two options below were the ones first offered; they stay as the record of what was not chosen.

This question is still open in the checklist ("Waiting on you", first ❓). Once temporalapp moves to adhintegrations, Gmail stops working until adhsdk's `AgenticDeveloperHubSDKMacOS` no longer loads its own Integrations copy. The question is whether the user accepts that gap or pulls Phase 8's unlink forward into Phase 6. This design works for either answer and does not assume one.

**Tasks that depend on the answer:**

- **Task 2, the MacOS unlink.** It removes:
  - `project.yml:259` (`- target: AgenticDeveloperHubSDKIntegrations` under MacOS);
  - `project.yml:1527-1529` (MacOSTests' Integrations dependency);
  - `macOS/Features/Integrations/` and `Tests/AgenticDeveloperHubSDKMacOSTests/Integrations/`;
  - `.cookr.json` root 168 (line 1343);
  - the implementation rows of the 8 macOS UI recipes, only if Task 2 runs before Task 1.
- **Task 8, the guard removal in adhintegrations.** It deletes:
  - `Gmail/Support/AdhsdkIntegrationsCopy.swift` and its test;
  - the calls at `GmailRESTClient.swift:160` and `MailIntegrationService.swift:328-330`;
  - `project.yml:344-349` (`ENABLE_MODULE_VERIFIER: NO`).
- **Task 7, the adhsdk pins of temporalapp and temporaltoolkit.**
- **The entry gate**, because it needs temporalapp's and temporaltoolkit's Phase 6 branches merged.

**If the gap is accepted:**

- Phase 6 merges temporaltoolkit and temporalapp as they are. Gmail stops from that merge onward.
- Phase 8 runs in order, Tasks 1-9.
- Gmail comes back when Task 7 moves temporalapp's and temporaltoolkit's adhsdk pins to the Phase 8 merge. Before that, the guard sees adhsdk's copy and stands down.
- Task 8 runs after Task 7.

**If the unlink is pulled into Phase 6:**

- Task 2 runs first, on its own adhsdk branch `adh-split-phase-8-unlink` (`proj wt create adh-split-phase-8-unlink`), and merges to adhsdk main before temporaltoolkit and temporalapp merge.
- Their Phase 6 branches then advance adhsdk to that merge. The guard finds no adhsdk copy, so Gmail never stops.
- In Phase 8, Task 2 becomes a check that `project.yml` has no `AgenticDeveloperHubSDKIntegrations` under MacOS or MacOSTests. Task 7 shrinks to whatever pins have not already moved.
- Task 2 deletes the macOS UI files ahead of their recipes. It must therefore also run `cookr implements <uuid> --remove <file>` for each of the 8 UI recipes, so `cookr validate` passes while those recipes still exist (see Recipes).

**Either way:**

- The guard is deleted (Task 8) only after every consumer of `ADHIntegrationsGmail` pins an adhsdk whose MacOS framework does not link Integrations. Those consumers are temporalapp and temporaltoolkit (Phase 6 design, consumer table).
- Deleting the guard earlier would bring back the duplicate-class problem the guard exists to prevent.

## Design

### 1. Recipes retire first, through cookr

cookr 0.23.13 has no retire or delete command (`cookr --help`). Its tools are `implements`, `update`, `compile`, `validate`, `check`, `status` and `adopt`.

The retirement is therefore:

1. Remove each stray implementation claim with `cookr implements`.
2. Delete the recipe folders with `git rm`.
3. Let `cookr update` rewrite `cookbook/index.json`.

Neither `index.json` nor `.cookr.json` is touched by hand.

**What is retired:** 32 recipes, all now in adhintegrations' cookbook under the same UUIDs.

- 31 under `cookbook/integrations/`;
- `adh/hub/integrations` (`45c318d7…`, implemented at `data/src/integrations/`).

Together they are 725 tracked files: `git ls-files cookbook/integrations cookbook/adh/hub/integrations cookbook/adh/hub/integrations.md | wc -l`. There is no `cookbook/integrations.md`.

**The stray claim:** `product-admin-site` (`2cb51edd-84c5-448a-a5dc-134d3f8b6c1c`) claims `packages/web/packages/features/adh-products/src/topics.ts`, a file Task 4 deletes.

**Trial on a scratch clone at `45aba24c9`:**

1. `cookr validate` exits 0 before any change.
2. `cookr implements 2cb51edd-84c5-448a-a5dc-134d3f8b6c1c --remove packages/web/packages/features/adh-products/src/topics.ts` removes 9 index lines. Passing the rdid instead fails with "matches no artifact", so the plan uses the UUID.
3. `git rm -r cookbook/integrations cookbook/adh/hub/integrations cookbook/adh/hub/integrations.md`, then `cookr update`, prints "dropped …" and "index.json: 32 change(s)" and exits 0.
4. `cookr validate` then reports `adh/hub/product-admin/product-admin-site.md` stale. `cookr compile --target doc cookbook/adh/hub/product-admin/product-admin-site` removes 1 line from it.
5. After that, `cookr validate` exits 0 and `cookr check` prints "Nothing to do".

No other adhsdk recipe links a moved UUID, and nothing outside the cookbook does.

The prose of `product-admin-site` (`cookbook/adh/hub/product-admin/product-admin-site/overview.md:8`) still names `@adh-sdk/adh-products`. Changing it is an edit to a part's text, so it waits on ❓ Q-recipe8 below.

**The 8 macOS UI recipes** retire in this step: `gmail-settings-model`, `gmail-settings-view`, `integrations-settings-panel` and `mail/{mail-browser-model, mail-browser-view-controller, mail-message-list-view-controller, mail-reader-view-controller, mail-sidebar-view-controller}`.

- They claim the files under `macOS/Features/Integrations/`.
- Retiring them first means the later code deletions leave no dangling implementation rows.
- The exception is when the Gmail answer pulls Task 2 forward. Then Task 2 removes those rows itself.

### 2. cookr roots: blocked on ❓ Q-roots

Four `.cookr.json` roots point at moved code:

| Root | `.cookr.json` line | Path | Deleted by |
|---|---|---|---|
| 94 | 899 | `packages/web/packages/data/src/integrations` | Task 5 |
| 166 | 1331 | `packages/apple/AgenticDeveloperHubSDK/Integrations` | Task 3 |
| 167 | 1337 | `packages/apple/AgenticDeveloperHubSDK/Mail` | Task 3 |
| 168 | 1343 | `packages/apple/AgenticDeveloperHubSDK/macOS/Features/Integrations` | Task 2 |

No root covers HubMail, HubMailBridge or the web packages.

Trial on the scratch clone, with the code deleted but the roots still listed:

- `cookr validate` exits 0.
- `cookr check`, `cookr status` and `cookr implements` exit 2 with "roots[94].path not found: packages/web/packages/data/src/integrations".
- `cookr adopt --rdid adhsdk` refuses with the same message and leaves the file unchanged. Its merge only adds entries (`adopt.py:93-94`).

So no cookr command can remove a root. The brief forbids editing `.cookr.json` by hand.

With the four roots removed by a simulated script, `cookr validate` and `cookr check` pass.

The removal of those roots, and so Tasks 2, 3 and 5, is ⏸ until the user answers Q-roots. The plan writes the root removal as its own step in each task, in two forms:

- **Answer "hand edit allowed":** run `scripts/remove_cookr_roots.py`, a one-off Python script written in that step. It deletes exactly the listed root objects by path and refuses if any other line changes. This follows the precedent of the `ignore` hand edit (notes, line 82).
- **Answer "cookr first":** install a cookr release that has a remove-root command, then run that command.

### 3. MacOS unlink (Task 2)

Task 2 removes:

- `project.yml:259`;
- `project.yml:1527-1529`. The comment at 1525-1526 belongs to the Scripting dependency at 1530 and stays.
- the folders `macOS/Features/Integrations/` (8 files) and `Tests/AgenticDeveloperHubSDKMacOSTests/Integrations/`;
- root 168.

13 files in those two folders import `AgenticDeveloperHubSDKIntegrations`, and no other MacOS or MacOSTests file does (`git grep -l 'import AgenticDeveloperHubSDKIntegrations' -- packages/apple`). The folders go with the link.

### 4. Apple targets (Task 3)

`packages/apple/AgenticDeveloperHubSDK/project.yml` ranges, deleted from the bottom up so earlier line numbers stay valid:

| Lines | What |
|---|---|
| 2526-2544 | two blank lines, the `AgenticDeveloperHubSDKIntegrations` scheme (2528-2543), one blank line |
| 2428-2474 | the HubMailBridge, Mail and HubMail schemes (2474 is blank; SemanticSearch starts at 2475) |
| 2417-2420 | the HubSync scheme's `test:` block (`config: Debug`, `targets: - AgenticDeveloperHubSDKHubMailTests`) (💡 below) |
| 2292-2293, 2270-2274 | MacOSTestsAll entries for the moved test targets |
| 2210-2212 | iOSAll entries |
| 2192, 2180-2182 | MacOSAll entries |
| 1095-1147 | Integrations comment and target (1096), IntegrationsTests (1116-1146), trailing blank line |
| 830-1009 | HubMail (830-859), HubMailTests (860-895), Mail (896-917), HubMailBridge (918-956), HubMailBridgeTests (957-1008), trailing blank line |
| 110-111 | the `AppAuth` package (💡 below) |

Folders deleted: `Integrations/`, `Mail/`, `HubMail/` and `HubMailBridge/`, plus `Tests/AgenticDeveloperHubSDK{Integrations,HubMail,HubMailBridge}Tests/`.

Then:

- `cc-xcgen packages/apple/AgenticDeveloperHubSDK` regenerates `project.pbxproj` and the schemes (AGENTS.md:164-166).
- XcodeGen does not delete stale scheme files, so `git rm` removes `xcshareddata/xcschemes/AgenticDeveloperHubSDK{HubMail,HubMailBridge,Integrations,Mail}.xcscheme`. `AgenticDeveloperHubSDKHubSync.xcscheme` is regenerated.
- `python3 tools/apple/aggregate_targets.py packages/apple/AgenticDeveloperHubSDK/project.yml` must exit 0. It exits 0 on main today.
- The three aggregates build with the `.claude/CLAUDE.md:228-236` commands, using DerivedData from `cc-xcbuild <scheme> --print-derived-data`.

`.abstractr.json` edits:

- Delete the tiers `apple-hubmail` (249-262), `apple-mail` (264-271), `apple-integrations` (273-285) and `apple-hubmailbridge` (287-303).
- Remove `"apple-integrations"` from `apple-macos.depends_on` (336).
- Remove `apple-integrations` (527) and `apple-hubmail`, `apple-hubmailbridge` and `apple-mail` (530-532) from `apple-tests.depends_on`.
- Then run `abstractr check`.

abstractr 0.1.25 has no command that edits tiers (`abstractr --help`: map, check, exports, init), so these edits are hand edits made by a Python script (💡).

### 5. Web packages (Task 4)

Delete `packages/web/packages/`:

- `features/integrations`
- `hub-mail`
- `features/adh-billing`
- `features/adh-products`
- `adh-site-homes`
- `features/shipr`

**Lockfile.** Every `@adh-sdk/<moved>` mention in `packages/web/pnpm-lock.yaml` sits inside these six importers' own blocks:

- `packages/adh-site-homes` at 320 (lines 325, 331, 361 and 385);
- `features/adh-billing` at 1301 (1309);
- `features/adh-products` at 1489 (1521);
- `features/integrations` at 2515;
- `features/shipr` at 3470 (3478);
- `hub-mail` at 3704.

So `pnpm install` in `packages/web` drops them, and the plan does not hand-edit the lockfile.

**`.abstractr.json` web edits:**

- Delete the `web-adh-site-homes` tier (661-676). No tier depends on it.
- Remove the `web-features` paths for adh-billing (785), adh-products (787), integrations (800) and shipr (811).
- `hub-mail` has no tier of its own; it is covered by `web-workspace` (`packages/web/`).

**`.versionr.json`.** versionr 0.4.5 has no command that removes a product, so this is a hand edit by script, following the Phase 2 precedent (💡). Remove these products:

- adh-site-homes (117-120)
- adh-billing (245-248)
- adh-products (261-264)
- integrations (365-368)
- shipr (453-456)
- hub-mail (477-480)

`versionr --json check` already exits 1 on main, for two problems this phase does not cause (hook "missing", apt-terminal cli). The test is that it reports no new problem.

**Comment and string mentions to rewrite:**

| File:line | Says | Becomes |
|---|---|---|
| `features/organizations/src/OrganizationsFeature.tsx:74` | `@adh-sdk/adh-products` | `@adh-features/products` |
| `features/personas/src/PersonaEditor.tsx:217,289,617` | `@adh-sdk/integrations` | `@adh-integrations/integrations` |
| `ui/src/components/split-divider.tsx:13` | `@adh-sdk/shipr` | `@adh-features/shipr` |
| `data/src/workspace-changes.ts:110` | `features/adh-products/src/warm.ts` | `adhfeatures' products/src/warm.ts` |
| `resource/src/group-topic-detail.tsx:18` | `features/adh-billing/src/BillingGroup.tsx` | `adhfeatures' billing/src/BillingGroup.tsx` |
| `next-preflight/src/__tests__/hoistable-deps.test.ts:129,132` | fixture `undeclared: @adh-sdk/integrations` | fixture `undeclared: @adh-sdk/example-missing` (💡) |

### 6. `@adh-sdk/data` integrations (Task 5)

Task 5:

- deletes `packages/web/packages/data/src/integrations/` (`index.ts`, `integrations.ts`, `wire.ts`, `__tests__/integrations.test.ts`) and `src/__tests__/oauth-state.test.ts`;
- removes the `"./integrations"` export from `data/package.json:90-94` and the entry `'src/integrations/index.ts'` from `data/tsup.config.ts:24`;
- removes root 94.

`persist.ts:138-177` stays. Its `ecosystem:<eco>:integration-connections` keys are still read by adhintegrations' pane (`IntegrationData.tsx:100`), as 💡 below records.

### 7. Other repos (Tasks 6-8, "Part B")

The brief says each task ends in a commit in adhsdk's phase-8 worktree. Three pieces of Phase 8 work live in other repos, so their commits land there (💡):

- **Task 6, cross-cookbook relinks.** ⏸ on the recipe question and Q-recipe8.
  - temporalapp `cookbook/app/mail/hub-mail` and `mail-window-controller` link `eb43aec5…/018e4a69` (mail-browser-view-controller) and `…/a6442464` (hub-mail). Its `.cookr.json:9` depends only on `eb43aec5`, so it also needs `cookr adopt --dependency` on adhintegrations' cookbook `e5c0d856…`.
  - whatsnowwebsite `whatsnow/hub/hub-api` and `whatsnow/temporal/email-page` link `018e4a69`, `6b0f3c52` (hub-mail-web-client) and `b3edb32d` (mail-browser-model). Its `.cookr.json:5` already depends on `e5c0d856`.
  - Both links break once each repo's adhsdk pin passes Phase 8, because adhsdk's index no longer lists those UUIDs.
  - The same links are present on temporalapp's `adh-split-phase-6` (27f2f23) and whatsnowwebsite's `adh-split-phase-7` (576aa2b).
- **Task 7, pin advances.** adhintegrations goes first: `ADHIntegrationsGmailUI-macOSTests` embeds adhsdk's `AgenticDeveloperHubSDKIntegrations` (`packages/apple/ADHIntegrations/project.yml:419-424`), so adhintegrations' `tools/xcgen.py` breaks as soon as its adhsdk pin passes Task 3. Those six lines are removed in the same commit that advances adhintegrations' pin. That commit must land before the automatic pointer advance (`4a37306` is one) moves the pin. Then temporalapp and temporaltoolkit advance `external/adhsdk` to the Phase 8 merge with `git -C external/adhsdk fetch origin && git -C external/adhsdk checkout <merge-sha>` then `git add external/adhsdk` (each repo's own submodule path; no `cc-sub-pointer-advance` exists on this host, `which cc-sub-pointer-advance` → not found). Other consumers pick it up in their normal pointer advances.
- **Task 8, guard removal in adhintegrations.** This also runs `cookr implements c448c9f4-195d-4625-a49d-22dd5468a914 --remove` (gmail-rest-client) for the two rows that claim the guard and its test (`cookbook/index.json` rows 850 and 857). The prose in `platform-notes.md:5` that describes the guard is a recipe-text edit, ⏸ on Q-recipe8.

adhfeatures `cookbook/features/products/overview.md:10` says adhsdk's recipe "still names adhsdk's own `adh-products` copy of `topics.ts` as the source until Phase 8". Fixing that sentence is also a recipe-text edit, ⏸ on Q-recipe8.

### 8. Notes and checklist (Task 9)

Task 9:

- writes `tools/phase8_leftovers.py` (the leftovers grep, exit 1 with one line per hit);
- appends a Phase 8 section to `docs/superpowers/plans/2026-12-03-adh-split-notes.md` in adhintegrations;
- ticks the Phase 8 checklist items that are done;
- leaves ⏸ items for the ones still waiting on a ❓.

## Tests (written in this phase, run in Phase 9)

Phase 8 adds no test code; it deletes tests that belong to moved code. The Phase 9 run proves the deletions. The commands are:

- `python3 tools/apple/aggregate_targets.py packages/apple/AgenticDeveloperHubSDK/project.yml` → exit 0.
- The three aggregate builds (`.claude/CLAUDE.md:228-236`) and `xcodebuild test -scheme AgenticDeveloperHubSDKMacOSTestsAll`.
- `pnpm -C packages/web -r test` and `pnpm -C packages/web -r build`.
- `cookr validate`, `cookr check`, `abstractr check`, and `versionr --json check` with no new problem.
- `git grep -nE 'AgenticDeveloperHubSDK(Integrations|Mail|HubMail|HubMailBridge)\b|@adh-sdk/(integrations|hub-mail|adh-billing|adh-products|adh-site-homes|shipr)\b|data/integrations' -- ':!cookbook/**/versions/**' ':!docs/**'` in adhsdk → empty.

Task 9 of the plan writes the last check as `tools/phase8_leftovers.py` in adhintegrations, so Phase 9 runs one command instead of retyping the grep.

## Proof

| Checklist item | Proof |
|---|---|
| `find_consumers.py` finds no consumer | `python3 tools/find_consumers.py` exits 0; the three extra greps are empty |
| Apple deletions | `aggregate_targets.py` exit 0; `phase8_leftovers.py` empty for Apple names; three aggregates build |
| Web deletions | `phase8_leftovers.py` empty for web names; `pnpm install --frozen-lockfile` passes on the committed lockfile |
| Recipes and tiers | `cookr validate` and `cookr check` pass; `abstractr check` passes; `jq '.tiers[].name' .abstractr.json` lists no moved tier |

## Merge order

1. If the Gmail answer is "pull forward": adhsdk `adh-split-phase-8-unlink` (Task 2) merges first, before Phase 6's temporaltoolkit and temporalapp merges.
2. adhsdk `adh-split-phase-8` (Tasks 1-5) merges after every Phase 6 and Phase 7 branch has merged, which the entry gate checks.
3. adhintegrations advances adhsdk and drops its test link (Task 7 Step 0), then temporaltoolkit, then temporalapp (Task 7).
4. adhintegrations removes the guard (Task 8) once both pins from step 3 are on their mains.
5. Recipe relinks (Task 6) merge with step 3, in each consumer's own branch, once Q-recipe8 is answered.

## Risks

- **A consumer outside `~/Development/projects` uses a moved name.** The gate only scans that tree. Its pinned SHAs keep building, because the deleted code stays in adhsdk's history.
- **`pnpm install` changes unrelated lockfile entries.** The plan runs `pnpm install --lockfile-only` and checks that the diff touches only the six importers and the hoisted entries they alone used.
- **adhintegrations' automatic pointer advance outruns Task 7 Step 0.** Its xcgen then fails on the missing `AgenticDeveloperHubSDKIntegrations` target. Step 0 runs right after adhsdk's merge, and if the advance lands first, Step 0 is the fix.
- **XcodeGen output drifts.** `cc-xcgen` is the canonical command, and the committed pbxproj is regenerated rather than hand-edited.

## Decisions taken as assumptions

- 💡 Phase 8: recipes are retired by `cookr implements --remove` for stray claims, `git rm` of the recipe folders, then `cookr update`, which rewrites `index.json`, because cookr 0.23.13 has no retire command. A reversal restores the folders from history (`git checkout <base> -- cookbook/integrations …`) and reruns `cookr update`.
- 💡 Phase 8: recipes retire (Task 1) before any code is deleted, so no implementation row points at a deleted file. A reversal deletes code first and removes the rows with `cookr implements --remove` in each code task.
- 💡 Phase 8: adhfeatures' `topics.ts` is not added as an implementation of adhsdk's `product-admin-site`. The claim is removed and no cross-repo claim replaces it. A reversal is `cookr implements 2cb51edd… --add` with an adhfeatures path, if cookr accepts one.
- 💡 Phase 8: the `AppAuth` package (`project.yml:110-111`) is removed, because `git grep AppAuth` finds it only in moved code and the pbxproj. A reversal restores the two lines and regenerates the project.
- 💡 Phase 8: the HubSync scheme loses its `test:` block (`project.yml:2417-2420`), because its only test target is `HubMailTests` and HubSync has no test target of its own. A reversal adds a HubSync test target.
- 💡 Phase 8: the `hoistable-deps.test.ts:129,132` fixture string becomes `@adh-sdk/example-missing`, so the leftovers grep stays empty. A reversal restores the old string and adds an exception to `phase8_leftovers.py`.
- 💡 Phase 8: `.abstractr.json` and `.versionr.json` are edited by a one-off Python script, because abstractr 0.1.25 and versionr 0.4.5 have no command for removing a tier or a product. Phase 2 edited `.versionr.json` by hand in the same way. A reversal restores the entries from the base commit.
- 💡 Phase 8: the gate adds three greps (UI type names, `@adh-sdk/data/integrations`, cross-cookbook UUID links) instead of teaching `find_consumers.py` those patterns. A reversal adds them to the scanner's name list.
- 💡 Phase 8: `persist.ts:138-177` and its `integration-connections` keys stay in `@adh-sdk/data`, because adhintegrations' pane reads them (`IntegrationData.tsx:100`). A reversal moves the keys into adhintegrations' hub-api and repoints the pane.
- 💡 Phase 8: Tasks 6-8 commit in temporalapp, temporaltoolkit, whatsnowwebsite, adhfeatures and adhintegrations, not in adhsdk's phase-8 worktree, because that is where the files are. A reversal is impossible without moving the files, so the alternative is to leave those edits out of Phase 8.
- 💡 Phase 8: the leftovers grep becomes `tools/phase8_leftovers.py` in adhintegrations, next to `find_consumers.py`. A reversal inlines the grep in the Phase 9 plan.
- 💡 Phase 8: adhintegrations drops `ADHIntegrationsGmailUI-macOSTests`' embed of adhsdk's Integrations (`project.yml:419-424`) in the same commit that advances its adhsdk pin (Task 7 Step 0), not with the guard in Task 8, because xcgen fails without it. A reversal holds adhintegrations' adhsdk pin below Task 3's merge until Task 8.
- 💡 Phase 8: the lockfile is regenerated with `pnpm install --lockfile-only`, not edited by hand, because every moved mention sits inside a deleted importer. A reversal is a hand edit of `pnpm-lock.yaml`.

## Open questions

- ❓ Q-roots (Phase 8): cookr 0.23.13 cannot remove a `.cookr.json` root. `cookr adopt` only adds entries (`adopt.py:93-94`) and refuses while a root path is missing. Once the moved code is deleted, `cookr check` and `cookr status` exit 2 on roots 94, 166, 167 and 168 (`.cookr.json:899,1331,1337,1343`). May those four root objects be removed by a Python script, as the `ignore` hand edit once was? Or must cookr first gain a remove-root command? **Blocks:** Tasks 2, 3 and 5 (their root steps, and so their commits).
- ❓ Q-recipe8 (Phase 8): does the answer to the Phase 7 recipe question (may live recipe parts be edited directly, then `cookr bump` and `cookr compile`) also cover these Phase 8 part edits?
  - adhsdk `product-admin-site/overview.md:8`;
  - adhfeatures `features/products/overview.md:10`;
  - adhintegrations `gmail-rest-client/platform-notes.md:5`;
  - the cross-cookbook relinks in temporalapp (two recipes) and whatsnowwebsite (two recipes).

  **Blocks:** Task 6 and the prose steps of Tasks 1 and 8.
- The Gmail question (checklist, Phase 6) is not new. Its effect on Phase 8 is described above.
