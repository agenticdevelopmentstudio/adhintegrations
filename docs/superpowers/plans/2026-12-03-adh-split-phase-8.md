# adh-split Phase 8 — adhsdk Cleanup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** adhsdk holds none of the moved code or recipes, and its macOS framework links no integrations target. The scope is the checklist in `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 8.

**Architecture:**
- **Retire recipes before deleting code.** Task 1 retires the 32 moved recipes through cookr, so no implementation row points at a deleted file.
- **Delete adhsdk code in three slices:**
  - Task 2: the MacOS unlink, which the Gmail question can pull forward;
  - Task 3: the Apple targets;
  - Task 4: the web packages, plus Task 5 for `@adh-sdk/data`'s integrations.
- **Then the other repos:**
  - Task 6: recipe relinks;
  - Task 7: adhsdk pin advances in adhintegrations (which drops its own test link to adhsdk's Integrations target), temporaltoolkit and temporalapp;
  - Task 8: removing the adhintegrations guard.
- **Task 9:** notes and the checklist.

**Tech Stack:** XcodeGen (`cc-xcgen`), xcodebuild (`cc-xcbuild`), pnpm 9 workspaces, cookr 0.23.13, abstractr 0.1.25, versionr 0.4.5, Python 3.

**Design:** `docs/superpowers/specs/2026-12-03-adh-split-phase-8-design.md`

## Global Constraints

- **Worktrees.** In adhsdk, run `proj wt create adh-split-phase-8` from `~/Development/projects/shared/adhsdk`. Tasks 1-5 work only in the path it prints (`<sdk>`). Tasks 6-8 run `proj wt create adh-split-phase-8` in the repo they name (`<wt>`). If the Gmail answer pulls Task 2 forward, Task 2 uses `proj wt create adh-split-phase-8-unlink` instead. Each repo merges on its own via `proj wt merge`, in the order under "Merge order" in the design.
- **Build only.** No tests and no code review in this phase. Phase 9 runs them. Builds, generators, `aggregate_targets.py`, `cookr validate/check`, `abstractr check` and `versionr --json check` do run.
- **Recipes.** Recipes, `.cookr.json` and `cookbook/index.json` are never hand-edited. They change only through `cookr implements`, `git rm` of recipe folders followed by `cookr update`, and `cookr compile`. The one exception is the root removal in Tasks 2, 3 and 5, which runs only in the form the answer to ❓ Q-roots allows. Run `cookr validate` and `cookr check` before each task's commit.
- **Tiers.** Never set `CC_ALLOW_ABSTRACTR`. Run `abstractr check` in `<sdk>` after every `.abstractr.json` change and fix what it refuses.
- **Scripts are Python.** The one-off edit scripts live in the scratch directory `$S` (the session scratchpad) and are never committed.
- **Git.**
  - Use plain, separate commands, never chained.
  - Stage with `git add <paths>` (or `git rm` for deletions), then `git commit --only <paths> -F $S/msg.txt`. The message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  - Push with `git push -u origin HEAD` after each task.
  - Never `git add -A`, `.` or `commit -a`.
  - Initialise submodules with `git submodule update --init <path>`, never `--recursive`.
- **Never bump a version.** `proj wt merge` bumps what versionr owns.
- **Never deploy.** No push to a production branch.
- **Line numbers** are those of adhsdk `45aba24c9`. Each edit script checks the anchor text before deleting a line. If main has moved, it stops, and you re-find the lines with `grep -n`.
- **Shorthands.**
  - `<sdk>` is the adhsdk phase-8 worktree.
  - `AY` is `<sdk>/packages/apple/AgenticDeveloperHubSDK`.
  - `W` is `<sdk>/packages/web`.
  - `$S` is the scratchpad.

## Task 0: Entry gate

**Depends on:** every Phase 6 and Phase 7 branch merged except temporaltoolkit's, temporalapp's and whatsnowwebsite's, which merge at the Temporal cutover (Task 10).
**Files:** none (read-only).

- [x] **Step 1:** In adhintegrations main, run `python3 tools/find_consumers.py > $S/fc.json; echo $?`. It must print 0, and `python3 -c "import json;d=json.load(open('$S/fc.json'));print(d.get('mixed'))"` must print `[]`. Hits in temporaltoolkit, temporalapp and whatsnowwebsite are expected and pass: they pin a pre-split adhsdk until Task 10. If any other repo hits, stop and report which repo still uses which name. On `45aba24c9`-era mains it exits 1 with 17 repos and `mixed = ['shared/temporaltoolkit']`.
- [x] **Step 2:** Run `rg -l 'MailBrowserViewController|IntegrationsSettingsPanel|GmailSettingsView|GmailSettingsModel|MailBrowserModel' ~/Development/projects --glob '*.swift' --glob '!**/adhsdk/**' --glob '!**/adhintegrations/**' --glob '!**/external/**' --glob '!**/temporalapp-mail-cli-adhsdk/**'`. For each hit, check that the file imports `ADHIntegrations*`, not `AgenticDeveloperHubSDK*`. Stop on any adhsdk import.
- [x] **Step 3:** Run `rg -l '@adh-sdk/data/integrations' ~/Development/projects --glob '!**/docs/**' --glob '!**/node_modules/**' --glob '!**/external/**'`. Only `adhsdk/packages/web/packages/features/integrations` may appear.
- [x] **Step 4:** Run the cross-cookbook scan, `python3 -c` over every `~/Development/projects/**/cookbook/**/*.md` outside adhsdk and adhintegrations, for `eb43aec5-c57d-48c2-acc5-f3ebae99aec1/<uuid>` with a uuid in `$S/moved_uuids.json`. Write the list from `index.json` keys whose `path` starts with `integrations/` or equals `adh/hub/integrations`. Record the hits. The expected hits are temporalapp `app/mail/hub-mail` and `app/mail/mail-window-controller`, and whatsnowwebsite `whatsnow/hub/hub-api` and `whatsnow/temporal/email-page`. They feed Task 6.

## Task 1: Retire the moved recipes

**Depends on:** Task 0.
**Files:**
- Delete: `<sdk>/cookbook/integrations/`, `<sdk>/cookbook/adh/hub/integrations/`, `<sdk>/cookbook/adh/hub/integrations.md`
- Modify (by cookr): `<sdk>/cookbook/index.json`, `<sdk>/cookbook/adh/hub/product-admin/product-admin-site.md`

- [x] **Step 1:** `cd <sdk>`, then `cookr validate`. Expect exit 0.
- [x] **Step 2:** `cookr implements 2cb51edd-84c5-448a-a5dc-134d3f8b6c1c --remove packages/web/packages/features/adh-products/src/topics.ts`. Expect 9 lines gone from `cookbook/index.json` (`git diff --stat`).
- [x] **Step 3:** If the Gmail answer pulled Task 2 forward and it has merged, the 8 UI recipes already lost their rows. Otherwise do nothing here.
- [x] **Step 4:** `git rm -r -q cookbook/integrations cookbook/adh/hub/integrations cookbook/adh/hub/integrations.md`. Expect 725 files (`git diff --cached --name-only | wc -l`).
- [x] **Step 5:** `cookr update`. Expect "dropped …" lines, "index.json: 32 change(s)", and exit 0.
- [x] **Step 6:** `cookr validate`. Expect one stale doc, `adh/hub/product-admin/product-admin-site.md`.
- [x] **Step 7:** `cookr compile --target doc cookbook/adh/hub/product-admin/product-admin-site`. Then `cookr validate` (exit 0) and `cookr check` ("Nothing to do").
- [x] **Step 8:** With `cookr edit` (the answer to Q-recipe8): in `cookbook/adh/hub/product-admin/product-admin-site/overview.md:8`, replace `@adh-sdk/adh-products` with `@adh-features/products`. Then run `cookr bump 2cb51edd-84c5-448a-a5dc-134d3f8b6c1c` and `cookr compile --target doc cookbook/adh/hub/product-admin/product-admin-site`. If it does not, leave line 8 and record it in the notes.
- [x] **Step 9:** Run `git add cookbook/index.json cookbook/adh/hub/product-admin`. Commit `cookbook/index.json cookbook/adh/hub/product-admin cookbook/integrations cookbook/adh/hub/integrations cookbook/adh/hub/integrations.md` with the subject `refactor(cookbook): retire the recipes that moved to adhintegrations`. Push.

## Task 2: Unlink Integrations from AgenticDeveloperHubSDKMacOS and MacOSTests

**Depends on:** the Gmail answer for when it runs (design, "The Gmail question"); ⏸ Q-roots for Step 5.
**Files:**
- Modify: `AY/project.yml` (lines 259 and 1527-1529), `AY/AgenticDeveloperHubSDK.xcodeproj/project.pbxproj`, `<sdk>/.cookr.json` (root 168, line 1343)
- Delete: `AY/macOS/Features/Integrations/`, `AY/Tests/AgenticDeveloperHubSDKMacOSTests/Integrations/`
- Modify (by cookr, pulled-forward case only): `<sdk>/cookbook/index.json`

- [x] **Step 1:** Write `$S/yml_cut.py`. It takes `project.yml` and a JSON list of `[first, last, anchor]`. It checks that line `first` contains `anchor`, deletes the ranges from the highest down, and refuses on any mismatch:

```python
import json, sys
path, spec = sys.argv[1], json.loads(sys.argv[2])
lines = open(path).read().split("\n")
for first, last, anchor in sorted(spec, key=lambda r: -r[0]):
    if anchor not in lines[first - 1]:
        sys.exit(f"line {first}: expected {anchor!r}, found {lines[first - 1]!r}")
    del lines[first - 1:last]
open(path, "w").write("\n".join(lines))
print(f"cut {len(spec)} range(s)")
```

- [x] **Step 2:** `python3 $S/yml_cut.py AY/project.yml '[[259,259,"- target: AgenticDeveloperHubSDKIntegrations"],[1527,1529,"- target: AgenticDeveloperHubSDKIntegrations"]]'`. The comment at 1525-1526 stays with the Scripting dependency.
- [x] **Step 3:** Pulled-forward case only (recipes not yet retired): run `cookr implements <uuid> --remove <file>` for every row whose location is under `macOS/Features/Integrations/`. List them with `python3 -c "import json;d=json.load(open('cookbook/index.json'))['entries'];[print(k,i['location']) for k,e in d.items() for i in e.get('implementations',[]) if 'macOS/Features/Integrations/' in i.get('location','')]"`. They belong to the 8 UI recipes.
- [x] **Step 4:** `git rm -r -q AY/macOS/Features/Integrations AY/Tests/AgenticDeveloperHubSDKMacOSTests/Integrations`.
- [x] **Step 5:** ⏸ Q-roots. Remove root `packages/apple/AgenticDeveloperHubSDK/macOS/Features/Integrations` from `.cookr.json`.
  - If the answer allows a script: run `python3 $S/remove_cookr_roots.py .cookr.json packages/apple/AgenticDeveloperHubSDK/macOS/Features/Integrations`, where the script is:

```python
import json, sys
path, drop = sys.argv[1], set(sys.argv[2:])
text = open(path).read()
data = json.loads(text)
before = len(data["roots"])
data["roots"] = [r for r in data["roots"] if r["path"] not in drop]
if before - len(data["roots"]) != len(drop):
    sys.exit(f"expected to drop {len(drop)} root(s), dropped {before - len(data['roots'])}")
open(path, "w").write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
```

  Then check that `git diff --stat .cookr.json` shows only the root's lines removed. If it shows other changes, the original formatting differed: stop and report.
  - If the answer is "cookr first": run cookr's remove-root command on that path.
- [x] **Step 6:** `cc-xcgen packages/apple/AgenticDeveloperHubSDK`, then `python3 tools/apple/aggregate_targets.py packages/apple/AgenticDeveloperHubSDK/project.yml` (exit 0).
- [x] **Step 7:** Build MacOS: `xcodebuild -workspace packages/apple/AgenticDeveloperHubSDK.xcworkspace -scheme AgenticDeveloperHubSDKMacOSAll -derivedDataPath "$(cc-xcbuild AgenticDeveloperHubSDKMacOSAll --print-derived-data)" build`.
- [x] **Step 8:** `cookr validate`, `cookr check`, `abstractr check AY/project.yml`.
- [x] **Step 9:** Run `git add AY/project.yml AY/AgenticDeveloperHubSDK.xcodeproj .cookr.json cookbook/index.json`. Commit those paths plus the two deleted folders with the subject `refactor(apple): AgenticDeveloperHubSDKMacOS stops linking Integrations`. Push. In the pulled-forward case, run `proj wt merge` now, before Phase 6's temporaltoolkit and temporalapp merge.

## Task 3: Delete the moved Apple targets

**Depends on:** Task 2 (in either order case); ⏸ Q-roots for Step 4.
**Files:**
- Modify: `AY/project.yml`, `AY/AgenticDeveloperHubSDK.xcodeproj/project.pbxproj`, `<sdk>/.abstractr.json`, `<sdk>/.cookr.json` (roots 166-167)
- Delete: `AY/Integrations/`, `AY/Mail/`, `AY/HubMail/`, `AY/HubMailBridge/`, `AY/Tests/AgenticDeveloperHubSDKIntegrationsTests/`, `AY/Tests/AgenticDeveloperHubSDKHubMailTests/`, `AY/Tests/AgenticDeveloperHubSDKHubMailBridgeTests/`, `AY/AgenticDeveloperHubSDK.xcodeproj/xcshareddata/xcschemes/AgenticDeveloperHubSDK{HubMail,HubMailBridge,Integrations,Mail}.xcscheme`

- [x] **Step 1:** Re-find the line numbers after Task 2 with `grep -n`. Task 2 removed line 259 and lines 1527-1529, so a range between them moves up by 1 and a range after 1529 moves up by 4; 110-111 does not move. Then run `$S/yml_cut.py` with these ranges, given here in `45aba24c9` numbering:
  - `[110,111,"AppAuth:"]`
  - `[830,1009,"# Hub Mail: the hub's Gmail tables"]`
  - `[1095,1147,"# Third-party service integrations"]`
  - `[2180,2182,"- AgenticDeveloperHubSDKMail"]`
  - `[2192,2192,"- AgenticDeveloperHubSDKIntegrations"]`
  - `[2210,2212,"- AgenticDeveloperHubSDKMail"]`
  - `[2270,2274,"- AgenticDeveloperHubSDKMail"]`
  - `[2292,2293,"- AgenticDeveloperHubSDKIntegrations"]`
  - `[2417,2420,"test:"]`
  - `[2428,2474,"AgenticDeveloperHubSDKHubMailBridge:"]`
  - `[2526,2544,""]`. Check by eye first that 2526-2527 are blank and 2528 is `AgenticDeveloperHubSDKIntegrations:`.
- [x] **Step 2:** `git grep -n -E 'AgenticDeveloperHubSDK(Integrations|Mail|HubMail|HubMailBridge)\b|AppAuth' -- AY/project.yml`. Expect nothing.
- [x] **Step 3:** `git rm -r -q AY/Integrations AY/Mail AY/HubMail AY/HubMailBridge AY/Tests/AgenticDeveloperHubSDKIntegrationsTests AY/Tests/AgenticDeveloperHubSDKHubMailTests AY/Tests/AgenticDeveloperHubSDKHubMailBridgeTests`.
- [x] **Step 4:** ⏸ Q-roots. Remove roots `packages/apple/AgenticDeveloperHubSDK/Integrations` and `packages/apple/AgenticDeveloperHubSDK/Mail`, in the form Task 2 Step 5 describes.
- [x] **Step 5:** Write `$S/abstractr_edit.py`. It loads `.abstractr.json` and:
  - deletes the tiers named `apple-hubmail`, `apple-mail`, `apple-integrations` and `apple-hubmailbridge`;
  - removes those four names from every tier's `depends_on`. They appear in `apple-macos` (line 336) and `apple-tests` (527 and 530-532).
  - writes the file back with `json.dumps(data, indent=2, ensure_ascii=False) + "\n"`;
  - prints the names it removed;
  - refuses if a named tier is missing.

  Run it on `<sdk>/.abstractr.json`. Check that `git diff .abstractr.json` shows only removals.
- [x] **Step 6:** `abstractr check`. Fix what it refuses.
- [x] **Step 7:** `cc-xcgen packages/apple/AgenticDeveloperHubSDK`. Then `git rm` the four stale scheme files listed above (XcodeGen does not delete them). Check that `git status --short AY/AgenticDeveloperHubSDK.xcodeproj` also shows `AgenticDeveloperHubSDKHubSync.xcscheme` modified.
- [x] **Step 8:** `python3 tools/apple/aggregate_targets.py packages/apple/AgenticDeveloperHubSDK/project.yml` (exit 0).
- [x] **Step 9:** Build `AgenticDeveloperHubSDKMacOSAll`, `AgenticDeveloperHubSDKMacOSTestsAll` and `AgenticDeveloperHubSDKiOSAll` (`-destination 'generic/platform=iOS Simulator'`) with the `.claude/CLAUDE.md:228-236` commands, each with `-derivedDataPath "$(cc-xcbuild <scheme> --print-derived-data)"`.
- [x] **Step 10:** `cookr validate`, `cookr check`.
- [x] **Step 11:** Run `git add AY/project.yml AY/AgenticDeveloperHubSDK.xcodeproj .abstractr.json .cookr.json`. Commit those paths plus the deleted folders and schemes with the subject `refactor(apple): delete the targets that moved to adhintegrations`. Push.

## Task 4: Delete the moved web packages

**Depends on:** Task 1.
**Files:**
- Delete: `W/packages/features/integrations`, `W/packages/hub-mail`, `W/packages/features/adh-billing`, `W/packages/features/adh-products`, `W/packages/adh-site-homes`, `W/packages/features/shipr`
- Modify: `W/pnpm-lock.yaml`, `<sdk>/.abstractr.json`, `<sdk>/.versionr.json`, `W/packages/features/organizations/src/OrganizationsFeature.tsx`, `W/packages/features/personas/src/PersonaEditor.tsx`, `W/packages/ui/src/components/split-divider.tsx`, `W/packages/data/src/workspace-changes.ts`, `W/packages/resource/src/group-topic-detail.tsx`, `W/packages/next-preflight/src/__tests__/hoistable-deps.test.ts`

- [x] **Step 1:** `git rm -r -q` the six package folders.
- [x] **Step 2:** `pnpm -C W install --lockfile-only`. Check `git diff --stat W/pnpm-lock.yaml`, then `git diff W/pnpm-lock.yaml | grep '^+' | grep -v '^+++'`. Expect no added lines except reordered hoisted entries. Stop if a package outside the six changes version.
- [x] **Step 3:** `pnpm -C W install --frozen-lockfile` (proves the lockfile).
- [x] **Step 4:** Write `$S/abstractr_web_edit.py`. It deletes the tier `web-adh-site-homes` (661-676) and removes these paths from `web-features.paths`:
  - `packages/web/packages/features/adh-billing` (785)
  - `packages/web/packages/features/adh-products` (787)
  - `packages/web/packages/features/integrations` (800)
  - `packages/web/packages/features/shipr` (811)

  It refuses if any is missing, writes with `indent=2` and a trailing newline, and prints what it removed. Run it, then `abstractr check`.
- [x] **Step 5:** Write `$S/versionr_edit.py`. It removes the products whose path is one of the six package folders. At `45aba24c9` they sit at `.versionr.json` lines 117-120, 245-248, 261-264, 365-368, 453-456 and 477-480. The script refuses unless it removes exactly six and writes with the file's indent. Then `versionr --json check > $S/vr.json; echo $?`. Compare it with main's output: no new problem may appear (main already reports hook "missing" and the apt-terminal cli).
- [x] **Step 6:** Rewrite the mentions:
  - `OrganizationsFeature.tsx:74`: `@adh-sdk/adh-products` → `@adh-features/products`
  - `PersonaEditor.tsx:217,289,617`: `@adh-sdk/integrations` → `@adh-integrations/integrations`
  - `split-divider.tsx:13`: `@adh-sdk/shipr` → `@adh-features/shipr`
  - `workspace-changes.ts:110`: `features/adh-products/src/warm.ts` → `adhfeatures' products/src/warm.ts`
  - `group-topic-detail.tsx:18`: `features/adh-billing/src/BillingGroup.tsx` → `adhfeatures' billing/src/BillingGroup.tsx`
  - `hoistable-deps.test.ts:129,132`: `@adh-sdk/integrations` → `@adh-sdk/example-missing` (both lines; they must stay equal)

  Run `abstractr check <file>` on each.
- [x] **Step 7:** `git grep -n -E '@adh-sdk/(integrations|hub-mail|adh-billing|adh-products|adh-site-homes|shipr)\b' -- packages ':!**/CHANGELOG.md'`. Expect nothing.
- [x] **Step 8:** `pnpm -C W -r build`.
- [x] **Step 9:** `cookr validate`, `cookr check` (no root covers these packages, so both pass).
- [x] **Step 10:** Run `git add` on the modified files. Commit them plus the six deleted folders with the subject `refactor(web): delete the packages that moved to adhintegrations and adhfeatures`. Push.

## Task 5: Delete `@adh-sdk/data`'s integrations

**Depends on:** Task 4; ⏸ Q-roots for Step 3.
**Files:**
- Delete: `W/packages/data/src/integrations/`, `W/packages/data/src/__tests__/oauth-state.test.ts`
- Modify: `W/packages/data/package.json` (lines 90-94), `W/packages/data/tsup.config.ts` (line 24), `<sdk>/.cookr.json` (root 94)

- [x] **Step 1:** `git rm -r -q W/packages/data/src/integrations W/packages/data/src/__tests__/oauth-state.test.ts`.
- [x] **Step 2:** Remove the `"./integrations": { … }` export (package.json 90-94, including the comma on the entry before or after it, so the JSON stays valid) and `'src/integrations/index.ts',` at tsup.config.ts:24. Check with `python3 -m json.tool W/packages/data/package.json > /dev/null`. Leave `src/persist.ts:138-177` untouched.
- [x] **Step 3:** ⏸ Q-roots. Remove root `packages/web/packages/data/src/integrations` in the form Task 2 Step 5 describes.
- [x] **Step 4:** `pnpm -C W --filter @adh-sdk/data build`, then `pnpm -C W -r build`.
- [x] **Step 5:** `git grep -n 'data/integrations\|src/integrations' -- packages/web`. Expect nothing.
- [x] **Step 6:** `cookr validate`, `cookr check`, `abstractr check W/packages/data/package.json`.
- [x] **Step 7:** Run `git add W/packages/data/package.json W/packages/data/tsup.config.ts .cookr.json`. Commit them plus the deleted paths with the subject `refactor(data): delete the integrations module that moved to adhintegrations`. Push. Then `proj wt merge` in adhsdk.

## Task 6: Relink consumer recipes to adhintegrations' cookbook

**Depends on:** Task 1 merged; `cookr edit` merged in adtoolkit.
**Files:**
- temporalapp `<wt>`: `.cookr.json` (by `cookr adopt --dependency`), `cookbook/app/mail/hub-mail/*.md`, `cookbook/app/mail/mail-window-controller/*.md`
- whatsnowwebsite `<wt>`: `cookbook/whatsnow/hub/hub-api/*.md`, `cookbook/whatsnow/temporal/email-page/*.md`

- [x] **Step 1:** In temporalapp, run `cookr adopt --dependency e5c0d856…` with the full adhintegrations cookbook ID from adhintegrations' `.cookr.json`. It adds adhintegrations' cookbook to the dependencies, next to `eb43aec5` (line 9).
- [x] **Step 2:** In each part from Task 0 Step 4, replace `eb43aec5-c57d-48c2-acc5-f3ebae99aec1/<uuid>` with `e5c0d856…/<uuid>` (same uuid), in current parts only, never `versions/`. Then run `cookr bump <recipe uuid>` and `cookr compile --target doc <recipe path>` for each recipe.
- [x] **Step 3:** Repeat Step 2 in whatsnowwebsite (`.cookr.json:5` already lists `e5c0d856`).
- [x] **Step 4:** In each repo, `cookr validate` and `cookr check`. Run `git add` on the changed recipe paths and `.cookr.json`, then commit them with the subject `docs(cookbook): link the moved mail recipes through adhintegrations`. Push.

## Task 7: Advance adhsdk in adhintegrations (temporaltoolkit and temporalapp move in Task 10)

**Depends on:** Task 5 merged. Steps 1-4 run inside Task 10, not here.
**Files:**
- adhintegrations `<wt>`: `external/adhsdk` gitlink, `packages/apple/ADHIntegrations/project.yml` (lines 419-424). The Xcode project is generated and not committed (AGENTS.md:78-80).
- temporaltoolkit `<wt>` and temporalapp `<wt>`: each `external/adhsdk` gitlink (find the path with `git config -f .gitmodules --get-regexp 'submodule\..*adhsdk.*\.path'`)

- [x] **Step 0 (adhintegrations, first and promptly):** `ADHIntegrationsGmailUI-macOSTests` embeds `AgenticDeveloperHubSDK/AgenticDeveloperHubSDKIntegrations` (`packages/apple/ADHIntegrations/project.yml:419-424`: a three-line comment, then the target with `embed` and `codeSign`). Once adhsdk's pin passes Task 3, `tools/xcgen.py` cannot find that target. In adhintegrations `<wt>`, run these in order:
  1. `git -C external/adhsdk fetch origin`
  2. `git -C external/adhsdk checkout <adhsdk merge sha>`
  3. `python3 $S/yml_cut.py packages/apple/ADHIntegrations/project.yml '[[419,424,"copy of the integrations code"]]'`
  4. `python3 tools/xcgen.py`
  5. `cc-xcbuild ADHIntegrationsCore` (AGENTS.md:65)

  Then run `git add external/adhsdk packages/apple/ADHIntegrations/project.yml` and commit those paths with the subject `chore(submodules): advance adhsdk past the Phase 8 cleanup`. Push, then `proj wt merge`. Until this lands, adhintegrations' automatic pointer advance (`chore(submodules): advance pointer(s) to latest: external/adhsdk`, e.g. `4a37306`) must not move the pin past Task 3's merge.
- [x] **Step 1:** In temporaltoolkit `<wt>`, run `git submodule update --init <path>`, `git -C <path> fetch origin`, `git -C <path> checkout <adhsdk merge sha>` and `git add <path>`.
- [x] **Step 2:** Build temporaltoolkit's Apple aggregate with `cc-xcbuild`, then confirm the built product has no `AgenticDeveloperHubSDKIntegrations.framework`: `find "$(cc-xcbuild <scheme> --print-derived-data)/Build/Products" -name 'AgenticDeveloperHubSDKIntegrations.framework'` must print nothing.
- [x] **Step 3:** Commit `<path>` with the subject `chore(submodules): advance adhsdk past the Phase 8 cleanup`. Push, then `proj wt merge`.
- [x] **Step 4:** Repeat Steps 1-3 in temporalapp, after temporaltoolkit has merged.

## Task 8: Delete the adhintegrations guard

**Depends on:** Task 10 merged (temporaltoolkit and temporalapp past the cleanup).
**Files:** adhintegrations `<wt>`:
- Delete: `packages/apple/ADHIntegrations/Gmail/Support/AdhsdkIntegrationsCopy.swift`, `packages/apple/ADHIntegrations/Tests/ADHIntegrationsGmailTests/AdhsdkIntegrationsCopyTests.swift`
- Modify: `packages/apple/ADHIntegrations/Gmail/Gmail/GmailRESTClient.swift` (line 160), `packages/apple/ADHIntegrations/Gmail/Service/MailIntegrationService.swift` (lines 328-330), `packages/apple/ADHIntegrations/project.yml` (344-349), `cookbook/index.json` (by cookr)

- [x] **Step 1:** `cookr implements c448c9f4-195d-4625-a49d-22dd5468a914 --remove packages/apple/ADHIntegrations/Gmail/Support/AdhsdkIntegrationsCopy.swift`, then the same with `--remove packages/apple/ADHIntegrations/Tests/ADHIntegrationsGmailTests/AdhsdkIntegrationsCopyTests.swift`.
- [x] **Step 2:** `git rm` the two files.
- [x] **Step 3:** Delete the `AdhsdkIntegrationsCopy.refuseIfLoaded` call at `GmailRESTClient.swift:160` and at `MailIntegrationService.swift:328-330`. Confirm with `git grep -n AdhsdkIntegrationsCopy`, which must print nothing.
- [x] **Step 4:** In `project.yml`, delete the comment and `ENABLE_MODULE_VERIFIER: NO` at 344-349 (`ADHIntegrationsGmailUI`), checking the anchor `Until Phase 8 retires` with `$S/yml_cut.py`. The comment at 419-421 already went with Task 7 Step 0. Then run `python3 tools/xcgen.py` (AGENTS.md:65).
- [x] **Step 5:** With `cookr edit` (the answer to Q-recipe8), delete the "Until Phase 8 …" sentence from `cookbook/integrations/gmail/gmail-rest-client/platform-notes.md:5`, then run `cookr bump c448c9f4-195d-4625-a49d-22dd5468a914` and `cookr compile --target doc cookbook/integrations/gmail/gmail-rest-client`. In adhfeatures `<wt>`, delete the "until Phase 8" clause from `cookbook/features/products/overview.md:10`, then bump and compile that recipe.
- [x] **Step 6:** Build the adhintegrations Apple aggregate with `cc-xcbuild`. Run `cookr validate`, `cookr check` and `abstractr check` on each changed source file.
- [x] **Step 7:** Run `git add` on the modified paths. Commit them plus the deleted ones with the subject `refactor(gmail): delete the guard against adhsdk's Integrations copy`. Push.

## Task 10: Temporal cutover

**Depends on:** Tasks 1-5 and Task 7 Step 0 merged; adhintegrations main holds Phases 1-7.
**Why last:** your answer to the Gmail question. Temporal keeps adhsdk's own integrations on main until this task, so Gmail never stops except during the cutover install.

- [x] **Step 1:** In each of temporaltoolkit, temporalapp and whatsnowwebsite, put the Phase 6 and Phase 7 branches' work on one branch per repo, rebased onto that repo's main (`proj wt rebase --no-squash --auto-resolve-conflicts false`).
- [x] **Step 2:** Run Task 7 Steps 1-3 in temporaltoolkit (adhsdk to the Phase 8 merge), and move its `external/adhintegrations` (or the climbing path's checkout) to adhintegrations main.
- [x] **Step 3:** In temporalapp, move `external/temporaltoolkit` to Step 2's head, `external/adhsdk` to the Phase 8 merge and `external/adhintegrations` to main; run `./install`'s xcgen step and build with `cc-xcbuild`. The built product must hold no `AgenticDeveloperHubSDKIntegrations.framework`.
- [x] **Step 4:** In whatsnowwebsite, move `external/temporaltoolkit` to Step 2's head and run `build_shared_deps.py` and the site build.
- [ ] ⏸ **Step 5:** Check Gmail works on the built (not installed) apps: temporald syncs Gmail and Temporal.app's mail browser reads it. Installing the build is the user's call, so the check runs on the build products; if it needs the user's Gmail sign-in, ask then.
- [x] **Step 6:** Review each branch's new commits (`/code-review medium`, whole branch), fix, then merge temporaltoolkit, then temporalapp, then whatsnowwebsite, re-pinning each dependent gitlink to the commit that landed on main.
- [x] **Step 7:** Task 8 (the guard) follows.

## Task 9: Leftovers script, notes and checklist

**Depends on:** Tasks 1-8 (⏸ steps recorded as waiting).
**Files:** adhintegrations `<wt>`: create `tools/phase8_leftovers.py` and `tools/phase8_leftovers_test.py`; modify `docs/superpowers/plans/2026-12-03-adh-split-notes.md` and `docs/superpowers/plans/2026-12-03-adh-split.md`.

- [x] **Step 1:** Write `tools/phase8_leftovers.py`. Given `--adhsdk <path>`, it runs `git -C <path> grep -n -E 'AgenticDeveloperHubSDK(Integrations|Mail|HubMail|HubMailBridge)\b|@adh-sdk/(integrations|hub-mail|adh-billing|adh-products|adh-site-homes|shipr)\b|data/src/integrations|@adh-sdk/data/integrations' -- ':!cookbook/**/versions/**' ':!docs/**' ':!**/CHANGELOG.md'`. It prints one line per hit and exits 1 on any hit, 0 on none.
- [x] **Step 2:** Write `tools/phase8_leftovers_test.py` (unittest). It builds a temp git repo with one hit and one clean file and asserts the exit codes. Do not run it (Phase 9 does).
- [x] **Step 3:** Append `## Phase 8: adhsdk cleanup` to the notes. Include each task's commit SHA, the Gmail answer taken, the Q-roots form used, and every ⏸ step left waiting.
- [x] **Step 4:** In the checklist, tick each Phase 8 item that is done and leave ⏸ items naming their ❓.
- [x] **Step 5:** Run `git add` on the four files, then commit them with the subject `docs(plan): record Phase 8`. Push.
