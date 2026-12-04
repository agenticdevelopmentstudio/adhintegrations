# adh-split Phase 7 — Web Consumers Move Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every web consumer builds against `@adh-integrations/*` and `@adh-features/*`, and none depends on the moved `@adh-sdk` packages. The scope is the checklist in `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 7, lines 97-112.

**Architecture:**
- **adh-tools closure:** `build_shared_deps.py` installs and builds adhsdk, then adhintegrations, then adhfeatures. A new `family_links.py` points each nested `external/adhsdk` (and adhfeatures' nested `external/adhintegrations`) at the site repo's own checkout. `fetch_submodules.py` calls it. All of it is fanned out to every closure repo.
- **adhsdk:** one comment fix in `registry.ts`. adhbackend then re-vendors it.
- **temporaltoolkit:** the desktop takes the mail browser from `@adh-integrations/mail-ui` and deletes its own copies. whatsnowwebsite follows.
- **Site repos:** each gains `websites/external/adhintegrations` and `websites/external/adhfeatures` and advances adhsdk to main.
  - Assembled sites (hub, hub-sdk and the six) move the moved packages from `toolkitPackages` to `repoPackages` and re-assemble.
  - Hand-written sites run the closure's `codemod_package_rename.py` and `add_toolkit_dep.py`.
- **Vitest:** hub, community and research merge `frameVitestShared` into `site/app-root/vitest.config.ts`.

**Tech Stack:** Python 3 (pytest for the closure, `unittest` elsewhere), pnpm 9 workspaces, Next.js, Vite/Vitest, tsup, git submodules, `assemble_site.py`, `closure`, `cookr`, `find_consumers.py`.

**Design:** `docs/superpowers/specs/2026-12-03-adh-split-phase-7-design.md`

## Global Constraints

- **Worktrees.** In each repo a task touches, run `proj wt create adh-split-phase-7` from that repo's main checkout, and work only in the path it prints. Each repo merges on its own via `proj wt merge`, in the order under "Merge order".
- **Build only.** No tests run and no code review in this phase. Phase 9 runs the tests. Tests are written. Builds, generators, `assemble_site.py --check` and `closure check` do run.
- **Read-only elsewhere.** adhintegrations and adhfeatures are not changed in this phase. Every repo's nested `external/` checkouts are not edited, except through the link step. If a build needs a change in adhintegrations or adhfeatures, report it in the notes. Do not make it.
- **Recipes.** No recipe file changes except through `cookr`. Run `cookr status` in every repo with a `.cookr.json` before its last commit.
- **Tiers.** Never set `CC_ALLOW_ABSTRACTR`. Run `abstractr check <file>` on every changed source file, and `abstractr check <file> --new` on every new one. Fix what it refuses.
- **Scripts are Python.** No shell scripts.
- **Git.**
  - Use plain, separate commands, never chained.
  - Stage with `git add <paths>`, then `git commit --only <paths> -F <scratch file>`. The message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  - Push after each task.
  - Never `git add -A`, `.` or `commit -a`.
  - Add submodules with `git submodule add <url> <path>`, then `git config -f .gitmodules submodule.<path>.ignore dirty`.
  - Initialise with `git submodule update --init <path>`, never `--recursive`.
- **Never bump a version.** `proj wt merge` bumps what versionr owns.
- **Never deploy.** No Vercel deploy and no push to a production branch. A Vercel build that runs on push to the work branch is fine to read.
- **Shorthands.**
  - `ADHSDK_MAIN` is adhsdk main's head (`e33e04746` at writing; take the live `git -C ~/Development/projects/shared/adhsdk rev-parse main`).
  - `<wt>` is the path `proj wt create` printed in the repo in question.
  - `ST` is `websites/external/adhsdk/packages/web/packages/site-template/tools`.
  - `WT` is `websites/tools` (the closure copy).
  - `INTEG_URL` is `https://github.com/agenticdevelopmentstudio/adhintegrations.git`, and `FEAT_URL` is `https://github.com/agenticdevelopmentstudio/adhfeatures.git`.
  - `FAMILY_REPO_PACKAGES` is `{"adhintegrations": ["hub-api", "pane"], "adhfeatures": ["billing", "products", "shipr", "site-homes"]}`.
  - `PEERS(app)` is the `missing-sdk-peers` list for that app in `scratchpad/phase-7/peers.out`. It is a starting point; the authority is `assemble_site.py`'s `peer_problems` output, or `next build`.

### Site procedure S (used by tasks 5-15)

These are the steps every closure site repo runs before and after its own edits.

- **S1.** `proj wt create adh-split-phase-7`, then `cd <wt>`.
- **S2.** Add the two family submodules:
  - `git submodule add INTEG_URL websites/external/adhintegrations`
  - `git submodule add FEAT_URL websites/external/adhfeatures`
  - `git config -f .gitmodules submodule.websites/external/adhintegrations.ignore dirty`
  - `git config -f .gitmodules submodule.websites/external/adhfeatures.ignore dirty`
  - `git -C websites/external/adhintegrations checkout origin/main`, and the same for adhfeatures.
- **S3.** Advance adhsdk:
  - `git submodule update --init websites/external/adhsdk`
  - `git -C websites/external/adhsdk fetch origin`
  - `git -C websites/external/adhsdk checkout ADHSDK_MAIN`
- **S4.** Fan out the closure (after Task 1 merges):
  - `python3 ~/Development/projects/tools/adh-tools/tools/closure/closure fanout --repo . --apply`
  - `python3 ~/Development/projects/tools/adh-tools/tools/closure/closure check --repo .` must exit 0.
- **S5.** Link and build the shared repos: `python3 WT/family_links.py`, then `python3 WT/build_shared_deps.py`. Both must exit 0. Check that `realpath websites/external/adhfeatures/external/adhsdk` equals `realpath websites/external/adhsdk`.
- **S6.** (The repo's own edits, in its task.)
- **S7.** `cd websites`, then `pnpm install` (this refreshes `pnpm-lock.yaml`), then `pnpm run lint`, then `pnpm run typecheck`.
- **S8.** Build each changed app with `python3 deployment/build <app> …`, where the repo has `deployment/build`. Otherwise run `cd websites/<app>` and then `pnpm build`.
- **S9.** `git grep -nE "@adh-sdk/(integrations|hub-mail|adh-billing|adh-products|adh-site-homes|shipr)\b" -- . ':!websites/external'` prints nothing.
- **S10.** Commit:
  - `.gitmodules`
  - the three gitlinks
  - the fanned-out `websites/tools/*`
  - the repo's edits
  - `websites/pnpm-lock.yaml`

  Then push.

## Waves

These are the waves `playbook_waves.py` computes from the **Depends on** lines.

| Wave | Tasks | Notes |
|---|---|---|
| 1 | 1, 2, 3 | adh-tools closure, adhsdk comment and temporaltoolkit are independent |
| 2 | 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 | whatsnow needs temporaltoolkit. Site repos need the closure. adhbackend needs adhsdk. |
| 3 | 17 | `find_consumers.py` over every branch, then over main after the merges |
| 4 | 18 | notes and checklist |

## Merge order

1. adh-tools (Task 1). The fan-outs in tasks 5-15 copy from adh-tools main.
2. adhsdk (Task 2).
3. temporaltoolkit (Task 3).
4. whatsnowwebsite (Task 4).
5. adhubwebsite, adhmarketing, adhplaceholders, shiprwebsite, adregistrywebsite, adtoolkitwebsite, adteamwebsite, addocswebsite, adcommunitywebsite, adcookbookwebsite and adresearchwebsite (tasks 5-15), in any order. Each waits for the ❓ on `GH_SUBMODULE_TOKEN` before it merges, because a merge to main triggers that repo's Vercel build.
6. adhbackend (Task 16).
7. Task 17's second run, over main.

agenticpersonaregistrywebsite gets the closure fan-out from Task 1, Step 8. It has no package to repoint.

---

### Task 1: adh-tools closure builds the three repos and keeps one adhsdk

**Depends on:** none

**Files:**
- Create `tools/closure/payload/workspace-tools/family_links.py`
- Create `tools/closure/payload/workspace-tools/test_family_links.py`
- Modify `tools/closure/payload/workspace-tools/build_shared_deps.py` (`prepare` at line 811, `build_toolkit` at 756, `_ensure_installed` at 468, `_state` at 692)
- Modify `tools/closure/payload/workspace-tools/fetch_submodules.py` (after the update loop, lines 105-115)
- Modify `tools/closure/payload/workspace-tools/test_build_shared_deps.py`
- Modify `tools/closure/payload/workspace-tools/test_fetch_submodules.py`

- [ ] **Step 1:** `proj wt create adh-split-phase-7` in `~/Development/projects/tools/adh-tools`.
- [ ] **Step 2:** Write `family_links.py`. Model it on adhfeatures' `tools/family_web.py` `link_nested` (lines 100-117).
  - `FAMILY = (("adhintegrations", ("adhsdk",)), ("adhfeatures", ("adhsdk", "adhintegrations")))`.
  - `link_family(websites: Path, build_host: bool) -> list[dict]`. For each family repo where `websites/external/<repo>/.git` exists, and each dep, it makes `external/<repo>/external/<dep>` a symlink to `../../<dep>`. The result is one of these:
    - `existing`: the correct link is already there.
    - `created`: replaced an empty directory, or the path was absent.
    - Refused (`NestedCheckout`): a link to elsewhere; or a populated directory when `build_host` is false.
    - `replaced`: a populated directory when `build_host` is true. It is removed with `shutil.rmtree`.
  - `build_host` defaults to whether `VERCEL` or `CI` is set.
  - `main()` prints `{"ok": bool, "links": [...], "error"?: str}` and exits 0, or 2 on a refusal.
  - It answers `--version` with the closure `VERSION`.
- [ ] **Step 3:** Write `test_family_links.py`. Cover: created; existing; wrong link refused; empty directory replaced; populated refused locally; populated replaced on a build host; unmounted repo skipped; JSON output and exit code.
- [ ] **Step 4:** `fetch_submodules.py`: after the loop succeeds, call `family_links.link_family(root / "websites", build_host=True)` and print its result. A refusal fails the fetch with exit 1.
  - `test_fetch_submodules.py` asserts that the call happens after `submodule update`, and that the call is skipped when a fetch fails.
- [ ] **Step 5:** `build_shared_deps.py`:
  - Add `FAMILY_ORDER = ("adhintegrations", "adhfeatures")` and `FAMILY_WEB = {r: WEBSITES / "external" / r / "packages" / "web" for r in FAMILY_ORDER}`.
  - `prepare()` first runs `family_links.link_family(WEBSITES, build_host=False)`.
  - After adhsdk is installed and built, for each mounted family repo in order:
    1. `_ensure_installed(FAMILY_WEB[r], r, env)`
    2. `run(pnpm(["-r", "--filter", "./packages/*", "build"]), FAMILY_WEB[r], env)`
  - The build is gated by a stamp entry per repo in `_state()` and `_recorded()`, so an unchanged repo is skipped.
  - `assert_toolkit_checked_out(root, submodule)` is reused for each mounted family repo.
  - `test_build_shared_deps.py` covers: the order (adhsdk, then adhintegrations, then adhfeatures); unmounted repos skipped; an unchanged stamp skips; a changed tree rebuilds only that repo.
- [ ] **Step 6:** Run `abstractr check` on each changed file and `abstractr check --new` on the two new ones. Build-only check: `python3 -m py_compile` on each changed `.py`. The tests are written, not run.
- [ ] **Step 7:** Commit and push. `proj wt merge`.
- [ ] **Step 8:** After the merge, fan the closure out to agenticpersonaregistrywebsite:
  1. In `~/Development/projects/websites/agenticpersonaregistrywebsite`, run `proj wt create adh-split-phase-7`.
  2. `closure fanout --repo . --apply`.
  3. `closure check --repo .`.
  4. Commit `websites/tools/*`, push, then `proj wt merge`.

  This repo mounts no family repo, so `link_family` and the family build are no-ops there. The site repos in tasks 5-15 fan out in their own S4.

### Task 2: adhsdk comment

**Depends on:** none

**Files:**
- Modify `~/Development/projects/shared/adhsdk/packages/web/packages/adh-registry/src/sites/registry.ts:275,950,996`

- [ ] **Step 1:** `proj wt create adh-split-phase-7` in `shared/adhsdk`.
- [ ] **Step 2:** In the three comments, replace `@adh-sdk/adh-site-homes` (and the bare `adh-site-homes` package mentions at 275 and 996) with `@adh-features/site-homes`. Change no code.
- [ ] **Step 3:** `cd packages/web`, then `pnpm --filter @adh-sdk/adh-registry build` (a build-only check).
- [ ] **Step 4:** Commit, push, `proj wt merge`.

### Task 3: temporaltoolkit's desktop takes `@adh-integrations/mail-ui`

**Depends on:** none

**Files:**
- Modify `.gitmodules`: add `packages/web/external/adhintegrations` with `ignore = dirty`.
- Modify `packages/web/pnpm-workspace.yaml`: add `external/adhintegrations/packages/web/packages/mail-ui` and `external/adhintegrations/packages/web/packages/hub-mail`.
- Create `packages/web/tools/link_family.py` (makes `external/adhintegrations/external/adhsdk -> ../../adhsdk`, by the rules of Task 1 Step 2).
- Create `packages/web/tools/link_family_test.py`.
- Modify `packages/web/packages/desktop/package.json`:
  - `peerDependencies` `@adh-integrations/mail-ui`
  - `devDependencies` `@adh-integrations/mail-ui: link:../../external/adhintegrations/packages/web/packages/mail-ui`
- Modify:
  - `packages/web/packages/desktop/src/apps/email.tsx`
  - `packages/web/packages/desktop/src/apps/desktop-apps.ts`
  - `packages/web/packages/desktop/src/index.ts:16,25`
- Delete:
  - `packages/web/packages/desktop/src/apps/mail-browser-view.tsx`
  - `packages/web/packages/desktop/src/model/mail-browser-model.ts`
  - `packages/web/packages/desktop/src/model/mail-browser-model.test.ts`
- Modify `packages/web/packages/desktop/src/ui/{desktop,icon-grid,icon-list}.test.tsx`, wherever they import the deleted files.
- Create `packages/web/packages/desktop/src/apps/email.test.tsx`.
- Modify `packages/web/packages/desktop/src/single-sdk-copy.test.ts`: add a case that mail-ui's `@adh-sdk/ui` resolves to the desktop's copy.
- Modify `.abstractr.json:48-52`, `.cookr.json`, and `cookbook/index.json` (through cookr only).

- [ ] **Step 1:** `proj wt create adh-split-phase-7` in `shared/temporaltoolkit`.
- [ ] **Step 2:** Add the submodule:
  1. `git submodule add INTEG_URL packages/web/external/adhintegrations`
  2. `git config -f .gitmodules submodule.packages/web/external/adhintegrations.ignore dirty`
  3. `git -C packages/web/external/adhintegrations checkout origin/main`
- [ ] **Step 3:** Write `link_family.py` and its test. Run `python3 packages/web/tools/link_family.py`, which must exit 0.
- [ ] **Step 4:** Make the edits listed under Files. `email.tsx` and `desktop-apps.ts` import `MailBrowserView` and the model types from `@adh-integrations/mail-ui`. `src/index.ts` drops the two re-exports.
- [ ] **Step 5:** Remove the two implementation rows, add the cookbook dependency, and check status:
  - `cookr implements --remove packages/web/packages/desktop/src/model/mail-browser-model.ts temporaltoolkit.ingredient.desktop.apps.email.email-app`
  - `cookr implements --remove packages/web/packages/desktop/src/apps/mail-browser-view.tsx temporaltoolkit.ingredient.desktop.apps.email.email-app`
  - `cookr adopt -p . --rdid temporaltoolkit --dependency packages/web/external/adhintegrations/cookbook`
  - `cookr status`
- [ ] **Step 6:** `.abstractr.json` drops the deleted paths. Run `abstractr check` on each changed file.
- [ ] **Step 7:** `cd packages/web`, then `pnpm install`, then `pnpm --filter @adh-integrations/hub-mail --filter @adh-integrations/mail-ui build`, then `pnpm --filter @whatsnow-toolkit/desktop build`, then `pnpm --filter @whatsnow-toolkit/desktop typecheck`.
- [ ] **Step 8:** Run `git grep -n "mail-browser-model\|mail-browser-view" -- packages/web/packages/desktop`. The only hits are imports from `@adh-integrations/mail-ui`.
- [ ] **Step 9:** Commit, push, `proj wt merge`. (The Phase 6 temporaltoolkit branch is separate and still waits on the Gmail question.)

### Task 4: whatsnowwebsite

**Depends on:** Task 3

**Files:**
- Modify `.gitmodules`: add `websites/external/adhintegrations` with `ignore = dirty`.
- Gitlinks: advance `websites/external/adhsdk` (to `ADHSDK_MAIN`) and `websites/external/temporaltoolkit` (to temporaltoolkit main).
- Modify `websites/pnpm-workspace.yaml`: add `external/adhintegrations/packages/web/packages/hub-mail` and `.../mail-ui`.
- Modify `websites/whatsnow/package.json:7,8,20`:
  - The `prep` and `prep:dev` scripts build `@adh-integrations/hub-mail` and `@adh-integrations/mail-ui`.
  - The dependency is `@adh-integrations/hub-mail: link:../external/adhintegrations/packages/web/packages/hub-mail`.
  - Add `@adh-integrations/mail-ui`.
- Modify:
  - `websites/whatsnow/next.config.ts:17`
  - `websites/whatsnow/src/lib/hub-api.ts:7-8`
  - `websites/whatsnow/src/app/email/page.tsx:4`
- Modify `websites/whatsnow/scripts/fetch-submodules.py:77-78`: list the new submodule, and run the link step after the update.
- Create `websites/whatsnow/src/app/email/page.test.tsx`.
- Modify `.cookr.json` (through cookr).

- [ ] **Step 1:** `proj wt create adh-split-phase-7` in `websites/whatsnowwebsite`.
- [ ] **Step 2:** Add the submodule, set `ignore = dirty`, and advance the two gitlinks. Then make `websites/external/adhintegrations/external/adhsdk -> ../../adhsdk`, using the same rules as `family_links.py`, from the fetch script.
- [ ] **Step 3:** Make the edits listed under Files. `hub-api.ts` imports from `@adh-integrations/hub-mail`. The email page imports `MailBrowserView` from `@adh-integrations/mail-ui`.
- [ ] **Step 4:** `cookr adopt -p . --rdid whatsnowwebsite --dependency websites/external/adhintegrations/cookbook`, then `cookr status`.
- [ ] **Step 5:** `cd websites`, then `pnpm install`. Then `cd whatsnow`, `pnpm run prep`, `pnpm build`.
- [ ] **Step 6:** Run S9's grep. Commit, push, and `proj wt merge`.

### Task 5: adhubwebsite

**Depends on:** Task 1

**Files:**
- Modify `.gitmodules`; gitlinks under `websites/external/`
- Modify `site/site.json`:
  - `toolkitPackages` drops `adh-site-homes`, `features/adh-billing`, `features/adh-products` and `features/integrations`.
  - Add `"repoPackages": FAMILY_REPO_PACKAGES`.
- Modify `sites/hub-sdk/site.json`:
  - `toolkitPackages` drops `adh-site-homes` and gains `PEERS(sdk.agenticdeveloperhub)` (19).
  - Add `"repoPackages": FAMILY_REPO_PACKAGES`.
- Modify `site/app-routes/(hub)/[workspace]/*/[[...path]]/page.tsx:19` (36 files)
- Modify `site/app-routes/(hub)/hub.css:43,76,77`
- Modify `site/app-routes/(hub)/integrations/oauth-callback/page.tsx:2`
- Modify `site/src/components/workspace/{feature-panels.tsx:11,83, feature-warmers.ts:49,54, ecosystem-topic-panels.tsx:5}`
- Modify `site/src/components/settings/{topics.ts:5, integrations/IntegrationsPanel.tsx:5}`
- Modify `site/src/components/personas/host-seams.tsx:45`, and every other `site/` hit `find_consumers.py` lists
- Modify the tests `site/src/components/workspace/ecosystemTopicRoute.test.tsx:30,31` and `hubDataScope.test.tsx:16`
- Modify `sites/hub-sdk/src/home-model.tsx:4`
- Modify `site/app-root/vitest.config.ts`
- Create `site/app-root/vitest.config.test.ts`
- Regenerated by the assembler (not hand-edited):
  - `websites/agenticdeveloperhub/**`, including `package.json`, `src/site/{next.ts,linked.ts}`, `vitest.config.ts` and the copied routes
  - `websites/sdk.agenticdeveloperhub/**`
- Modify `.cookr.json` (through cookr)
- `websites/tools/*` (fan-out), `websites/pnpm-lock.yaml`

- [ ] **Step 1:** S1-S5.
- [ ] **Step 2:** `python3 WT/codemod_package_rename.py --root site --root sites/hub-sdk` with these moves:
  - `@adh-sdk/adh-site-homes=@adh-features/site-homes`
  - `@adh-sdk/adh-billing=@adh-features/billing`
  - `@adh-sdk/adh-products=@adh-features/products`
  - `@adh-sdk/integrations=@adh-integrations/pane`
  - `@adh-sdk/shipr=@adh-features/shipr`
- [ ] **Step 3:** Edit both `site.json` files as listed under Files.
- [ ] **Step 4:** Assemble each app, and repeat until clean:
  1. `python3 ST/assemble_site.py --site .`
  2. `python3 ST/assemble_site.py --site sites/hub-sdk`

  Add each peer that `peer_problems` names to the `toolkitPackages` or `repoPackages.<repo>` it names. Then rerun both with `--check`; both must exit 0.
- [ ] **Step 5:** `site/app-root/vitest.config.ts`:
  - `import { frameVitestShared } from '@adh-sdk/site-template/vitest'` and `import { linkedPackages } from './src/site/linked'`.
  - Export `mergeConfig(frameVitestShared(linkedPackages), defineConfig({...existing}))`, so the existing aliases stay.
  - `REACT_DEDUP_DEPS` gains `/^@adh-integrations\//` and `/^@adh-features\//`.
  - Write `vitest.config.test.ts`, asserting that `ssr.noExternal` matches `@adh-features/site-homes` and `@adh-integrations/pane`.
  - Re-assemble.
- [ ] **Step 6:** Add both cookbooks and check status:
  - `cookr adopt -p . --rdid adhubwebsite --dependency websites/external/adhintegrations/cookbook`
  - `cookr adopt -p . --rdid adhubwebsite --dependency websites/external/adhfeatures/cookbook`
  - `cookr status`
- [ ] **Step 7:** S7. S8 with the apps `agenticdeveloperhub` and `sdk.agenticdeveloperhub`. S9.
- [ ] **Step 8:** S10. Then `proj wt merge` (after the ❓ on the token is answered).

### Task 6: adhmarketing

**Depends on:** Task 1

**Files:**
- Modify `.gitmodules`; gitlinks under `websites/external/`
- Modify `websites/<app>/package.json` and `websites/<app>/src/home-model.tsx:5` for all 31 apps. These are the `adhmarketing/*` lines of `peers.out`: authentication, billing, codereviews, communities, customers, dashboards, devices, domains, ecosystems, education, games, gamification, integrations, knowledgebases, messages, messaging, narratives, notes, notifications, orgs, personas, products, projects, recipes, registries, sites, storage, stores, testing, personabuilder and teambuilder.
- Modify `websites/agenticdeveloperbilling/{app/claim/ClaimPurchase.tsx:8, src/site.css:9}`
- Modify `websites/agenticdeveloperproducts/src/site.css:16,28`
- Modify `websites/agenticdeveloperintegrations/app/integrations/oauth-callback/page.tsx:2`
- `websites/tools/*` (fan-out), `websites/pnpm-lock.yaml`

- [ ] **Step 1:** S1-S5.
- [ ] **Step 2:** Run the codemod with four moves:
  ```
  python3 WT/codemod_package_rename.py \
    '@adh-sdk/adh-site-homes=@adh-features/site-homes:link:../external/adhfeatures/packages/web/packages/site-homes' \
    '@adh-sdk/adh-billing=@adh-features/billing:link:../external/adhfeatures/packages/web/packages/billing' \
    '@adh-sdk/adh-products=@adh-features/products:link:../external/adhfeatures/packages/web/packages/products' \
    '@adh-sdk/integrations=@adh-integrations/pane:link:../external/adhintegrations/packages/web/packages/pane'
  ```
- [ ] **Step 3:** For each app, add the family packages it now lacks, from `@adh-features/{billing,products,shipr,site-homes}` and `@adh-integrations/{hub-api,pane}`, plus `PEERS(app)`. Use `python3 WT/add_toolkit_dep.py '<name>=link:../external/<repo>/packages/web/packages/<dir>'`, or `link:../external/adhsdk/packages/web/packages/<dir>` for an sdk peer. Each run is scoped to that app's changed files.
- [ ] **Step 4:** S7. S8 with `python3 deployment/build` (all 31 apps). S9.
- [ ] **Step 5:** S10. Then `proj wt merge` (after the token ❓).

### Task 7: adhplaceholders

**Depends on:** Task 1

**Files:**
- Modify `.gitmodules`; gitlinks
- Modify `websites/<app>/package.json` and `websites/<app>/src/home-model.tsx:5` for agenticdeveloperacademy, consultants, consulting, help, news, store, support, tools and agenticteamregistry.
- `websites/tools/*`, `websites/pnpm-lock.yaml`

- [ ] **Step 1:** S1-S5.
- [ ] **Step 2:** Run the codemod with the site-homes move from Task 6 Step 2.
- [ ] **Step 3:** Add the missing family packages and `PEERS(app)` per app, as in Task 6 Step 3.
- [ ] **Step 4:** S7-S9 (S8: `python3 deployment/build` for the 9 apps). S10, then `proj wt merge` (after the token ❓).

### Task 8: shiprwebsite

**Depends on:** Task 1

**Files:**
- Modify `.gitmodules`; gitlinks
- Modify `websites/shipr.agenticdeveloperhub/package.json:18,20,21`, `src/home-model.tsx:5`, `app/integrations/oauth-callback/page.tsx:2` and `src/site.css:7`
- `websites/tools/*`, `websites/pnpm-lock.yaml`

- [ ] **Step 1:** S1-S5.
- [ ] **Step 2:** Run the codemod with the site-homes and integrations moves from Task 6, plus `'@adh-sdk/shipr=@adh-features/shipr:link:../external/adhfeatures/packages/web/packages/shipr'`.
- [ ] **Step 3:** Add the missing family packages (billing, products and hub-api) and the sdk peers, as in Task 6 Step 3.
- [ ] **Step 4:** S7-S9 (S8: the `shipr.agenticdeveloperhub` app). S10, then `proj wt merge` (after the token ❓).

### Task 9: adregistrywebsite

**Depends on:** Task 1

**Files:**
- Modify `.gitmodules`; gitlinks
- Modify `websites/agenticdeveloperregistry/package.json:18` and `src/home-model.tsx:5`
- `websites/tools/*`, `websites/pnpm-lock.yaml`

- [ ] **Step 1:** S1-S5.
- [ ] **Step 2:** Run the codemod with the site-homes move. Add the missing family packages and the sdk peers.
- [ ] **Step 3:** S7-S9 (S8: `agenticdeveloperregistry`). S10, then `proj wt merge` (after the token ❓).

### Tasks 10-15: the six assembled sites

Each is its own task in its own repo. All six depend on Task 1, and all six share the steps below.

| Task | Repo | App | `home-model.tsx` line | Vitest merge |
|---|---|---|---|---|
| 10 | adtoolkitwebsite | agenticdevelopertoolkit | 5 | no `site/app-root/vitest.config.ts` |
| 11 | adteamwebsite | agenticdeveloperteam | 5 | none |
| 12 | addocswebsite | agenticdeveloperdocs | 5 | none |
| 13 | adcommunitywebsite | agenticdevelopercommunity | 5 | yes |
| 14 | adcookbookwebsite | agenticdevelopercookbook | 5 | none |
| 15 | adresearchwebsite | agenticdeveloperresearch | 8 | yes |

**Depends on:** Task 1

**Files (per repo):**
- Modify `.gitmodules`; gitlinks
- Modify `site/site.json`:
  - `toolkitPackages` drops `adh-site-homes` and gains the sdk peers `peer_problems` names.
  - Add `"repoPackages": FAMILY_REPO_PACKAGES`.
- Modify `site/src/home-model.tsx` (the line in the table)
- For tasks 13 and 15 only: modify `site/app-root/vitest.config.ts`, and create `site/app-root/vitest.config.test.ts`.
- Regenerated by the assembler: `websites/<app>/{package.json, src/home-model.tsx, src/site/next.ts, src/site/linked.ts, vitest.config.ts}`
- `websites/tools/*`, `websites/pnpm-lock.yaml`

- [ ] **Step 1:** S1-S5.
- [ ] **Step 2:** `site/src/home-model.tsx` imports from `@adh-features/site-homes/<subpath>`, keeping the subpath. Edit `site/site.json` as listed.
- [ ] **Step 3:** Run `python3 ST/assemble_site.py --site .` and add what `peer_problems` names until it is clean. Then `python3 ST/assemble_site.py --site . --check` must exit 0. Confirm that `websites/<app>/src/site/next.ts` `transpilePackages` lists `@adh-features/*` and `@adh-integrations/*`, and no old name.
- [ ] **Step 4:** Tasks 13 and 15 only: merge `frameVitestShared(linkedPackages)` as in Task 5 Step 5, add the two scopes to `REACT_DEDUP_DEPS`, write `vitest.config.test.ts`, and re-assemble.
- [ ] **Step 5:** S7. S8: `python3 deployment/build <app>`. S9.
- [ ] **Step 6:** S10. Then `proj wt merge` (after the token ❓).

### Task 16: adhbackend re-vendors the registry

**Depends on:** Task 2 (merged)

**Files:**
- Gitlink `external/adhsdk` (advance to adhsdk main)
- Modify `src/adh/src/vendor/sites-registry.ts` (generated)

- [ ] **Step 1:** `proj wt create adh-split-phase-7` in `services/adhbackend`.
- [ ] **Step 2:** `git submodule update --init external/adhsdk`, then `git -C external/adhsdk fetch origin`, then `git -C external/adhsdk checkout <adhsdk main after Task 2>`.
- [ ] **Step 3:** `python3 src/adh/tools/vendor-sites-registry.py`, then `python3 src/adh/tools/vendor-sites-registry.py --check`, which must exit 0. Confirm that `src/adh/src/vendor/sites-registry.ts` lines 292, 967 and 1013 name `@adh-features/site-homes`.
- [ ] **Step 4:** Commit the gitlink and `sites-registry.ts`. Push, then `proj wt merge`. Never deploy adhbackend.

### Task 17: `find_consumers.py` proof

**Depends on:** tasks 3-16

- [ ] **Step 1:** Run `python3 tools/find_consumers.py --json > <scratch>/fc-branches.json` from adhintegrations, with each consumer's checkout on its `adh-split-phase-7` worktree (point `--root` at a directory of those worktrees, or run per repo).
  - Expected: no consumer has a non-empty `old.web`.
  - Record `mixed`.
- [ ] **Step 2:** After every merge in "Merge order", run `python3 tools/find_consumers.py --json` over `~/Development/projects` (main checkouts).
  - Expected: no `old.web` anywhere.
  - Expected: `mixed` is empty. If `shared/temporaltoolkit` is still listed, it is the Phase 6 Swift side, which waits on the Gmail question (❓). Record it as the one blocked item, not as a Phase 7 failure.
  - The exit code is 0 once Phase 6's branches have merged as well.
- [ ] **Step 3:** In each of the 11 site repos, `realpath websites/external/adhfeatures/external/adhsdk` equals `realpath websites/external/adhsdk`.

### Task 18: notes and checklist

**Depends on:** Task 17

**Files:**
- Modify `docs/superpowers/plans/2026-12-03-adh-split.md` (Phase 7 items)
- Modify `docs/superpowers/plans/2026-12-03-adh-split-notes.md`
- Modify `docs/planning/STATUS.md`

- [ ] **Step 1:** Mark each Phase 7 item ✅ that its task proved. The `find_consumers.py` item keeps its blocked note while temporaltoolkit is mixed. Tests are marked written.
- [ ] **Step 2:** The notes record:
  - each repo's branch and merge commit
  - the peers added per app
  - Task 17's two `find_consumers.py` results
  - any adhintegrations or adhfeatures change a build needed
  - the two ❓ answers
- [ ] **Step 3:** Commit and push in adhintegrations' phase branch.
