# adh-split Phase 5 — the web features move into adhfeatures Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `@adh-features/billing`, `products`, `site-homes` and `shipr` build in adhfeatures' own pnpm workspace, with `@adh-sdk/*` and `@adh-integrations/pane` as peer dependencies and one copy of adhsdk on disk. adhsdk is unchanged.

**Architecture:**

- **adhfeatures** gets adhintegrations' conventions, plus two submodules: `external/adhsdk` and `external/adhintegrations`.
- **`tools/family_web.py`:**
  - replaces adhintegrations' uninitialized nested `external/adhsdk` with a symlink to adhfeatures' own copy;
  - builds both submodules' web workspaces, writing ignored output only;
  - proves the single copy by realpath.
- **The four packages** sit flat under `packages/web/packages/` on `featureTsup`/`featureVitest` presets. They are copied from adhsdk and renamed. Each gets a new recipe through cookr, in a cookbook that depends on adhsdk's and adhintegrations'.

**Tech Stack:** Python 3 (stdlib, unittest), TypeScript 5.7, pnpm 9.15.9, tsup 8, vitest 4, cookr 0.23.10, abstractr 0.1.25, versionr 0.4.4.

**Design:** `docs/superpowers/specs/2026-12-03-adh-split-phase-5-design.md`.

## Global Constraints

- **Worktrees:**
  - adhfeatures: `proj wt create adh-split-phase-5`, run in `~/Development/projects/shared/adhfeatures`. Every task except Task 12 works there.
  - Task 12 edits adhintegrations' notes and checklist, in the adhintegrations worktree these docs live in.

  Work only in the path each command prints. Each repo merges on its own (`proj wt merge`, which runs versionr).
- **Build and type-check only.** Run no `vitest`, no `pnpm test`, no `python3 tools/*_test.py` and no code review. Phase 9 runs the tests.
  - From the worktree's `packages/web`, run `pnpm install`, then `pnpm --filter @adh-features/<n> run lint` (`tsc --noEmit`) and `pnpm --filter @adh-features/<n> run build`.
  - A Python file must compile: `python3 -m py_compile <file>`.
- **Read-only submodules.** Copy from `external/adhsdk` and `external/adhintegrations`; never edit their tracked files. Only `tools/family_web.py` writes there: ignored `node_modules/` and `dist/`, plus the one symlink. Never run `git submodule update --recursive`.
- **Recipes:** recipes, `.cookr.json` and `cookbook/index.json` change only through the `cookr` CLI.
- **Tiers:** never set `CC_ALLOW_ABSTRACTR`. Run `abstractr check <file> --new` on each new source file, and fix the placement on any finding.
- **Scripts are Python.**
- **Git:** commands are plain and separate. `git add` your new paths, then `git commit --only <your paths> -F <scratch file>`, ending the message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Push after each task.
- **Never bump a version.**
- **Shorthands:**
  - `R` is the adhfeatures worktree root;
  - `P` is `R/packages/web/packages`;
  - `A` is `R/external/adhsdk/packages/web/packages`;
  - `I` is `R/external/adhintegrations`.

## Waves

As `playbook_waves.py` computes them. It serializes tasks that name the same file or command: `pnpm install`, which rewrites `packages/web/pnpm-lock.yaml`, and `cookr adopt`/`update`, which rewrite `.cookr.json` and `cookbook/index.json`.

- Wave 1: Task 1.
- Wave 2: Task 2. It needs Task 1's submodules.
- Wave 3: Task 3 (shipr). Wave 4: Task 4 (billing). Wave 5: Task 5 (products). These run one at a time on the lockfile.
- Wave 6: Task 6 (site-homes). It peers on the other three.
- Wave 7: Tasks 7 and 8. Task 7 is versionr; Task 8 is the shipr recipe. They share no file.
- Wave 8: Task 9 (billing recipe). Wave 9: Task 10 (products recipe). Wave 10: Task 11 (site-homes recipe, which relates to the other three). These run one at a time on `.cookr.json`.
- Wave 11: Task 12.

---

### Task 1: conventions, submodules, workspace and presets

**Depends on:** none
**Files:**
- Create:
  - `R/AGENTS.md`, `R/android/README.md`, `R/windows/README.md`, `R/.gitmodules`, `R/.abstractr.json`;
  - `R/packages/web/{package.json,pnpm-workspace.yaml,.npmrc,tsconfig.base.json,vitest.setup.ts}`;
  - `P/tsup.preset.ts`, `P/vitest.preset.ts`.
- Create (through tools): `R/.versionr.json`, `R/VERSION` (`versionr adopt`); `R/.cookr.json`, `R/cookbook/cookbook.json`, `R/cookbook/index.json` (`cookr adopt`).
- Modify: `R/README.md`, `R/.gitignore`, `R/.claude/CLAUDE.md`.

- [ ] **Step 1:** `proj wt create adh-split-phase-5` in `~/Development/projects/shared/adhfeatures`, then work in the printed path.
- [ ] **Step 2:** Add the submodules:
  - `git submodule add https://github.com/agenticdevelopmentstudio/adhsdk.git external/adhsdk`, then `git -C external/adhsdk checkout ad3655a3e4335c0332b6a7fa6152c297c02928d0`;
  - `git submodule add https://github.com/agenticdevelopmentstudio/adhintegrations.git external/adhintegrations`, then `git -C external/adhintegrations checkout 89cf69ebc9f0278244625a21bb5e24bcb9e45b9f`.

  Do not recurse. Add `ignore = dirty` under `[submodule "external/adhintegrations"]` in `.gitmodules`. `git submodule status` shows both pins, and `ls external/adhintegrations/external/adhsdk` is empty.
- [ ] **Step 3:** Write the conventions, per the design's "Repo conventions":
  - `.gitignore` gains `node_modules/`, `DerivedData/` and `*.xcodeproj`;
  - `AGENTS.md`, with Apple listed as "none yet";
  - `.claude/CLAUDE.md`: development types python and typescript; the Layout table; Build/run as `git submodule update --init external/adhsdk external/adhintegrations` (never `--recursive`), then `python3 tools/family_web.py`, then `cd packages/web && pnpm install && pnpm build`; and the Versioning section copied from `I/.claude/CLAUDE.md`;
  - `android/README.md` and `windows/README.md`, as `I`'s;
  - `README.md`.
- [ ] **Step 4:** Copy `I/packages/web/{package.json,pnpm-workspace.yaml,.npmrc,tsconfig.base.json,vitest.setup.ts}` into `R/packages/web/`. In `package.json`, the name becomes `adhfeatures`; keep the overrides, scripts, devDependencies and engines.
- [ ] **Step 5:** Write `P/tsup.preset.ts` and `P/vitest.preset.ts`.
  - `tsup.preset.ts` exports `featureTsup(entry)`: adhsdk's `A/features/tsup.preset.ts` with `/^@adh-integrations\//` and `/^@adh-features\//` added to `external`.
  - `vitest.preset.ts` exports `featureVitest({ passWithNoTests, setupFiles, dedupe })` and `assertFeaturePackageDir`, shaped as `I/packages/web/packages/vitest.preset.ts`. Its inline pattern is `/[\\/]external[\\/](adhsdk|adhintegrations)[\\/]/` and its setup file is `'../../vitest.setup.ts'`.
- [ ] **Step 6:** Write `.abstractr.json` with the design's tier table. `abstractr map` lists every tier, and `abstractr check P/tsup.preset.ts --new` and `abstractr check P/vitest.preset.ts --new` are clean.
- [ ] **Step 7:** Run `versionr adopt`, then `versionr show`. It lists `adhfeatures` at `.` with `VERSION`.
- [ ] **Step 8:** Run `cookr adopt --rdid adhfeatures --dependency external/adhsdk/cookbook --dependency external/adhintegrations/cookbook`. Then `cookr validate` passes, and `cookbook/cookbook.json` names both dependencies and a new UUID.
- [ ] **Step 9:** Commit and push (the submodule gitlinks, `.gitmodules` and the files above).

### Task 2: `tools/family_web.py`

**Depends on:** 1
**Files:**
- Create: `R/tools/family_web.py`, `R/tools/family_web_test.py`

- [ ] **Step 1:** Write `family_web.py` on the model of `I/tools/adhsdk_web.py`: the same docstring style, `--root`, `--version` (prints `family_web.py <VERSION>`), an injected `run=subprocess.run`, and the `OSError` handling. Its constants:
  - `ADHSDK_WEB = Path("external/adhsdk/packages/web")`;
  - `INTEGRATIONS_WEB = Path("external/adhintegrations/packages/web")`;
  - `NESTED = Path("external/adhintegrations/external/adhsdk")`;
  - `ADHSDK_PACKAGES`, the design's 23 names as `@adh-sdk/<n>`;
  - `INTEGRATION_PACKAGES = ("@adh-integrations/hub-api", "@adh-integrations/pane")`.

  It does, in order:
  1. Check that both `package.json` files exist. If one is missing, print `{"error": ...}` and exit 2.
  2. Run `link_nested(root)`:
     - an empty directory or a missing path becomes a symlink to `../../adhsdk`;
     - a symlink with that target is accepted;
     - anything else gets an error naming `git submodule deinit external/adhintegrations/external/adhsdk`, and exit 2.
  3. Run adhsdk's install and build steps, then adhintegrations'. Each step runs with `cwd` set and `stdout=sys.stderr`, and the first failure stops the run.
  4. Set `single_copy` by comparing the realpaths, as in the design.
  5. Set `adhsdk_pins` from `git -C <root> ls-tree HEAD external/adhsdk` and `git -C <root>/external/adhintegrations ls-tree HEAD external/adhsdk`, with `match`.

  It prints one JSON object and exits 0 only when `ok`.
- [ ] **Step 2:** Write `family_web_test.py` (unittest, temp root, fake `run`) covering the cases the design's Tests section lists. Then run `python3 -m py_compile tools/family_web.py tools/family_web_test.py`.
- [ ] **Step 3:** `python3 tools/family_web.py` prints `"ok": true` and `"single_copy": true`. Check that `git -C external/adhsdk status --porcelain` is empty, and that `git status` in `R` shows no `external/adhintegrations` change. `abstractr check tools/family_web.py --new` is clean.
- [ ] **Step 4:** Commit and push.

### Task 3: `@adh-features/shipr`

**Depends on:** 2
**Files:**
- Create: `P/shipr/**` (copied from `A/features/shipr`, 73 files), `P/shipr/src/__tests__/exports.test.ts`
- Modify: `R/packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** Copy `A/features/shipr` to `P/shipr`, leaving out `node_modules/` and `dist/`. Apply the rename regex to every file. The 16 sites the design lists all change, and the `sources.css:31` comment says "peers".
- [ ] **Step 2:** Rewrite `package.json` per the design:
  - name `@adh-features/shipr`, version 0.1.0;
  - the peers: pane, auth, data, resource, ui, next, react, react-dom;
  - dependencies `lucide-react` only;
  - `link:` devDependencies, with the four `@adh-sdk` paths and pane checked by `ls`;
  - `clean` as the `node -e` one-liner;
  - the exports unchanged.

  `tsconfig.json` extends `../../tsconfig.base.json`. `tsup.config.ts` and `vitest.config.ts` import from `'../tsup.preset'` and `'../vitest.preset'`.
- [ ] **Step 3:** Write `exports.test.ts`, per the design.
- [ ] **Step 4:** From `packages/web`, run `pnpm install`, then `pnpm --filter @adh-features/shipr run lint` and `run build`. The rename grep over `P/shipr` prints nothing. If `tsc` reports two React type copies, add the design's `paths` fallback.
- [ ] **Step 5:** Run `abstractr check` on the new test, then commit and push.

### Task 4: `@adh-features/billing`

**Depends on:** 3
**Files:**
- Create: `P/billing/**` (copied from `A/features/adh-billing`, 30 files), `P/billing/src/test/vitest-setup.ts`, `P/billing/src/__tests__/exports.test.ts`
- Modify: `R/packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** Copy, then rename (12 sites). The `tsup.config.ts:12` comment names `@adh-integrations/pane`.
- [ ] **Step 2:** Rewrite `package.json` as in Task 3, with name `@adh-features/billing` and the exports `.`, `./parse`, `./context`, `./claim` and `./sources.css` kept.
- [ ] **Step 3:** Write `src/test/vitest-setup.ts`: `afterEach(() => getToolkitQueryClient().clear())`, importing from `@adh-sdk/data/query`. Then `vitest.config.ts` is `featureVitest({ setupFiles: ['./src/test/vitest-setup.ts'] })`, keeping the QueryClient comment.
- [ ] **Step 4:** Write `exports.test.ts`, per the design.
- [ ] **Step 5:** Run `pnpm install`, then `lint` and `build` for `@adh-features/billing`. The rename grep is empty and `dist/claim.js` exists.
- [ ] **Step 6:** Run `abstractr check` on the two new files, then commit and push.

### Task 5: `@adh-features/products`

**Depends on:** 4
**Files:**
- Create: `P/products/**` (copied from `A/features/adh-products`, 17 files), `P/products/src/__tests__/exports.test.ts`
- Modify: `R/packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** Copy, then rename (8 sites).
- [ ] **Step 2:** Rewrite `package.json`, with name `@adh-features/products`. It peers pane, the 12 `@adh-sdk` packages in the design's table, and next/react/react-dom. Its exports are `.`, `./topics` and `./sources.css`.
- [ ] **Step 3:** Write `exports.test.ts`.
- [ ] **Step 4:** Run `pnpm install`, then `lint` and `build`. The rename grep is empty.
- [ ] **Step 5:** Run `abstractr check`, then commit and push.

### Task 6: `@adh-features/site-homes`

**Depends on:** 3, 4, 5
**Files:**
- Create: `P/site-homes/**` (copied from `A/adh-site-homes`, 57 files), `P/site-homes/vitest.config.ts`, `P/site-homes/src/__tests__/exports.test.ts`
- Modify: `R/packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** Copy, then rename (20 sites).
- [ ] **Step 2:** Rewrite `package.json`:
  - name `@adh-features/site-homes`, version 0.1.0;
  - the peers: `@adh-features/billing`, `products` and `shipr` at `^0.1.0`, pane, the 19 `@adh-sdk` packages in the design's table, and next/react/react-dom;
  - no dependencies;
  - devDependencies: the three siblings as `workspace:*`, the `link:`s, and the original dev list plus `vitest`, `@testing-library/react` and `jsdom` as the feature packages carry them;
  - scripts gain `test` (`vitest run`);
  - the 50 export keys unchanged.
- [ ] **Step 3:**
  - `tsup.config.ts` imports `'../tsup.preset'` in place of `'../features/tsup.preset'`;
  - `tsconfig.json` gains the test exclude;
  - `vitest.config.ts` is `featureVitest()`.
- [ ] **Step 4:** Write `exports.test.ts`: the four lists of 49 ids are equal, per the design.
- [ ] **Step 5:** Run `pnpm install`, then `lint` and `build` for `@adh-features/site-homes`. Then run `pnpm -r build`. The rename grep over all of `P` prints nothing. `ls P/site-homes/dist/sites | wc -l` counts the built site modules.
- [ ] **Step 6:** Run `abstractr check`, then commit and push.

### Task 7: the web versionr products

**Depends on:** 6
**Files:**
- Modify: `R/.versionr.json`

- [ ] **Step 1:** Run `versionr --json init --dry-run --force`. Add the four `package_json` entries (billing, products, site-homes, shipr) exactly as printed. Do not add the `packages/web` root.
- [ ] **Step 2:** Run `versionr check` and `versionr show`, then commit and push.

### Task 8: the `features/shipr` recipe

**Depends on:** 6
**Files:**
- Modify (through `cookr adopt`): `R/.cookr.json`
- Create (through cookr): `R/cookbook/features/shipr/` (source folder), `R/cookbook/features/shipr.md`
- Modify (through cookr): `R/cookbook/index.json`

- [ ] **Step 1:** Run `cookr adopt --rdid adhfeatures --root packages/web/packages/shipr/src:web:ui:features/shipr`. `git diff .cookr.json` shows only the added root.
- [ ] **Step 2:** Run `cookr prompt extract --tier features/shipr --out-dir <scratch>/briefs`.
  - Dispatch one writer subagent (`claude-sonnet-4-6`) on the brief to write `cookbook/features/shipr.md`. It relates `e5c0d856-2aa0-45f3-b171-c548098fbdfb/fe75c37d-af15-4409-8a51-fb9a8d87d88d` (pane), and draws its conformance vectors from the 26 shipr tests and the `./types`, `./client` and `./sources.css` exports.
  - Then run the brief's verify pass in a second subagent.
- [ ] **Step 3:** Run `cookr convert cookbook/features/shipr.md`, `cookr update`, `cookr implements shipr packages/web/packages/shipr/src/ --platform web`, then `cookr confirm shipr --platform web`.
- [ ] **Step 4:** `cookr validate` passes, and `cookr status` shows 0 uncovered under `packages/web/packages/shipr/src`. Commit and push.

### Task 9: the `features/billing` recipe

**Depends on:** 8
**Files:** as Task 8, for `billing`.

- [ ] **Step 1:** Run `cookr adopt --rdid adhfeatures --root packages/web/packages/billing/src:web:ui:features/billing`.
- [ ] **Step 2:** Run `cookr prompt extract --tier features/billing --out-dir <scratch>/briefs`, then the writer and verify subagents, as in Task 8.
  - The recipe relates to the pane.
  - Its vectors come from the 10 billing tests and the `./parse`, `./context` and `./claim` exports.
- [ ] **Step 3:** Run `cookr convert`, `update`, `implements billing packages/web/packages/billing/src/ --platform web`, then `confirm billing --platform web`.
- [ ] **Step 4:** Run `cookr validate` and `cookr status`, then commit and push.

### Task 10: the `features/products` recipe

**Depends on:** 9
**Files:** as Task 8, for `products`.

- [ ] **Step 1:** Run `cookr adopt --rdid adhfeatures --root packages/web/packages/products/src:web:ui:features/products`.
- [ ] **Step 2:** Run `cookr prompt extract --tier features/products --out-dir <scratch>/briefs`, then the writer and verify subagents.
  - The recipe relates to the pane, and to `eb43aec5-c57d-48c2-acc5-f3ebae99aec1/2cb51edd-84c5-448a-a5dc-134d3f8b6c1c` (adhsdk's product-admin-site, which still claims adhsdk's `topics.ts`).
  - Its vectors come from the 4 products tests.
- [ ] **Step 3:** Run `cookr convert`, `update`, `implements products packages/web/packages/products/src/ --platform web`, then `confirm products --platform web`.
- [ ] **Step 4:** Run `cookr validate` and `cookr status`, then commit and push.

### Task 11: the `features/site-homes` recipe

**Depends on:** 10
**Files:** as Task 8, for `site-homes`.

- [ ] **Step 1:** Run `cookr adopt --rdid adhfeatures --root packages/web/packages/site-homes/src:web:ui:features/site-homes`.
- [ ] **Step 2:** Run `cookr prompt extract --tier features/site-homes --out-dir <scratch>/briefs`, then the writer and verify subagents.
  - The recipe relates to `features/billing`, `features/products` and `features/shipr`.
  - Its vectors come from the 49-id invariant and the new exports test.
- [ ] **Step 3:** Run `cookr convert`, `update`, `implements site-homes packages/web/packages/site-homes/src/ --platform web`, then `confirm site-homes --platform web`.
- [ ] **Step 4:** `cookr validate` passes, and `cookr status` shows 0 uncovered under all four roots. Commit and push.

### Task 12: notes and checklist

**Depends on:** 7, 11
**Files:**
- Modify (in adhintegrations): `docs/superpowers/plans/2026-12-03-adh-split-notes.md`, `docs/superpowers/plans/2026-12-03-adh-split.md`

- [ ] **Step 1:** Add a "Phase 5" section to the notes. It records:
  - what moved, with file counts;
  - the two pins and the `family_web.py` prerequisite (no `--recursive`);
  - the single-copy symlink;
  - anything a task reported: a `paths` fallback, a pin mismatch, a peer-resolution warning.
- [ ] **Step 2:** Mark the Phase 5 items (lines 72-80) done in the checklist, and copy the design's 💡 Phase 5 lines into the assumptions. Commit and push.
