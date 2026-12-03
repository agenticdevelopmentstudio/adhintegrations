# adh-split Phase 4 — a single copy of adhsdk for web consumers Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A site or package that links packages from adhintegrations or adhfeatures loads one copy of each `@adh-sdk` package. Its generated `transpilePackages` names the new packages.

**Architecture:**

- **adhsdk site-template:**
  - `assemble_site.py` learns the sibling repos through a `FAMILY_REPOS` table and a `site.json` `repoPackages` key. It reads their manifests through each repo's `pnpm-workspace.yaml`, walks `workspace:`/`link:` dependencies and sibling-repo family peers into `transpilePackages`, and writes `src/site/linked.ts`.
  - `@adh-sdk/site-template/next` turns that list into one per-file alias map, for Turbopack and webpack.
  - A new `@adh-sdk/site-template/vitest` gives the matching `dedupe` + inline fragment.
- **temporaltoolkit desktop:** declares the same Vitest fragment locally and keeps the family scopes external in tsup.
- **Each repo works on its own `adh-split-phase-4` branch and merges separately.**

**Tech Stack:** Python 3 (stdlib, unittest), TypeScript 5.7, pnpm 9.15.9, tsup 8, vitest 4, vite 8, Next 16.4.5 (Turbopack), cookr 0.23.10, abstractr 0.1.25, versionr.

**Design:** `docs/superpowers/specs/2026-12-03-adh-split-phase-4-design.md`.

## Global Constraints

- **Worktrees:**
  - adhsdk: `proj wt create adh-split-phase-4`, run in `~/Development/projects/shared/adhsdk`.
  - temporaltoolkit: the same command, run in `~/Development/projects/shared/temporaltoolkit`.

  Work only in the path each command prints. Each repo merges on its own (`proj wt merge`, which runs versionr), and adhsdk merges first. Consumers bump their adhsdk submodule in Phase 7, not here.
- **Build and type-check only.** Run no `vitest`, no `pnpm test`, no `python3 tools/*_test.py` and no code review. Phase 9 runs the tests.
  - adhsdk: from the worktree's `packages/web`, run:
    - `pnpm install`;
    - `pnpm --filter @adh-sdk/site-template exec tsc --noEmit`;
    - `pnpm --filter @adh-sdk/site-template run build`.

    Do not use site-template's `lint` script: it also runs the Python tests.
  - temporaltoolkit: from the worktree's `packages/web`, run:
    - `pnpm install`;
    - `pnpm --filter @whatsnow-toolkit/desktop run lint` (`tsc --noEmit`);
    - `pnpm --filter @whatsnow-toolkit/desktop run build`.
  - A Python file must compile: `python3 -m py_compile <file>`.
- **Read-only elsewhere:** adhintegrations' `external/adhsdk`, the website repos and adhfeatures are only read. `assemble_site.py --check` writes nothing.
- **No recipe changes:** none of the touched paths is under a cookr root in either repo (design, "Recipes"). Recipes, `.cookr.json` and `cookbook/index.json` change only through the `cookr` CLI. Run `cookr status` before each commit, and if a path shows as newly uncovered, adopt it through `cookr`.
- **Tiers:** never set `CC_ALLOW_ABSTRACTR`. Run `abstractr check <file> --new` on each new source file, and fix the placement on any finding.
- **Scripts are Python.**
- **Git:** commands are plain and separate. `git add` your new paths, then `git commit --only <your paths> -F <scratch file>`, ending the message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Push after each task.
- **Never bump a version.**
- **Shorthands:**
  - `S` is the adhsdk worktree's `packages/web/packages/site-template`;
  - `D` is the temporaltoolkit worktree's `packages/web/packages/desktop`;
  - `AW` is `~/Development/projects/websites/adhubwebsite`, read only.

## Waves

As `playbook_waves.py` computes them. It serializes tasks that name the same file or command: `assemble_site.py` and its test, site-template's `pnpm install`/build, and each repo's lockfile.

- Wave 1: Tasks 1 and 7. These are the two repos, which share nothing.
- Wave 2: Tasks 2 and 6 (`assemble_site.py` and `build-site.py`, which are separate files with separate tests).
- Wave 3: Task 3. It edits `assemble_site.py` and its test after Task 2.
- Wave 4: Task 4. The skeleton imports Task 3's `linked.ts`.
- Wave 5: Task 5. It uses Task 4's `frameLinkedAliases`, and it runs `pnpm install`, which rewrites adhsdk's lockfile.
- Wave 6: Task 8.

---

### Task 1: adhsdk worktree and baseline

**Depends on:** none
**Files:** none

- [ ] **Step 1:** In `~/Development/projects/shared/adhsdk`, run `proj wt create adh-split-phase-4` and work in the path it prints.
- [ ] **Step 2:** From `packages/web`, run `pnpm install`, `pnpm --filter @adh-sdk/site-template exec tsc --noEmit` and `pnpm --filter @adh-sdk/site-template run build`. All three exit 0 before anything changes. Record any failure as the baseline in the task report, rather than fixing unrelated breakage.
- [ ] **Step 3:** From `S`, run `python3 tools/assemble_site.py --site AW --check`, which writes nothing. Record its exit code and output as the baseline (0 or 1). Task 5 compares against it.

### Task 2: `toolkit_packages` follows the sibling repos

**Depends on:** 1
**Files:**
- Modify: `S/tools/assemble_site.py`, `S/site.schema.json`
- Modify: `S/tools/assemble_site_test.py`

- [ ] **Step 1:** Beside `SITE_TOOLKIT` (`assemble_site.py:60`), add:
  - `FAMILY_REPOS = {"adhintegrations": Path("websites/external/adhintegrations/packages/web"), "adhfeatures": Path("websites/external/adhfeatures/packages/web")}`;
  - `FAMILY_SCOPES = ("@adh-sdk/", "@adh-integrations/", "@adh-features/")`.

  Give the table a comment: the order is the build order (spec line 182), and a missing checkout contributes nothing.
- [ ] **Step 2:** Add `workspace_globs(web: Path) -> list[str]`. It reads `web/"pnpm-workspace.yaml"` with a stdlib line parser:
  - read the `- '<glob>'` items under a top-level `packages:` key, until the next top-level key;
  - strip the quotes;
  - drop `!` negations and any glob that contains `..`;
  - strip a leading `./`;
  - return `[]` when the file is missing.
- [ ] **Step 3:** Replace `workspace_manifests(web)` with `family_manifests(site: Path, web: Path) -> dict[str, Manifest]`. `Manifest` is a small dataclass with `data: dict`, `path: Path` and `repo: str | None`; the repo is `None` for adhsdk.
  - adhsdk is read through `WORKSPACE_MANIFEST_GLOBS`, as today.
  - Then, for each repo in `FAMILY_REPOS` order with `root = site / path`, read `root.glob(g + "/package.json")` for each `g` in `workspace_globs(root)`.
  - A name already present raises `Refused([f"{name} is defined by both {first} and {second}"])`, giving both paths relative to `site`.

  `toolkit_packages` gains a `site` argument. Update its one caller (`assemble_site.py:1284`) and pass `site` from `plan_app`.
- [ ] **Step 4:** The walk in `toolkit_packages`:
  - from `dependencies`, follow specs that start with `workspace:` or `link:`;
  - when the package's `Manifest.repo` is not `None`, also follow `peerDependencies` keys that start with a `FAMILY_SCOPES` prefix and have a manifest.

  Leave the rest unchanged (start set, `sorted` result).
- [ ] **Step 5:** In `plan_package` (`:991-1032`), add `repoPackages` (default `{}`):
  - Refuse a key not in `FAMILY_REPOS`: `repoPackages: unknown repo {key}; known: adhintegrations, adhfeatures`.
  - For each directory, require `site / FAMILY_REPOS[key] / "packages" / dir / "package.json"`, with the toolkit's wording `… is not a package under websites/external/<repo>/packages/web/packages`.
  - Link it as `"link:" + relpath(that dir, app)`, keyed by the manifest's `name`.
  - Refuse a name that `toolkitPackages`, a template dependency or a site `dependencies` entry already links.
- [ ] **Step 6:** After `plan_package` links everything, check unmet peers. For every reached package whose `Manifest.repo` is not `None`, each `peerDependencies` key with a `FAMILY_SCOPES` prefix must be among the app's `link:` dependencies. Otherwise add the problem `{pkg} needs peer {peer}; add it to toolkitPackages` (for `@adh-sdk/*`) or `… to repoPackages.{repo}` (for the others, naming the repo that holds its manifest).
- [ ] **Step 7:** `site.schema.json` gains `repoPackages`: an object with `additionalProperties: false`, properties `adhintegrations` and `adhfeatures`, and each an array of strings using `toolkitPackages`' pattern. Its description: "Package directories under websites/external/<repo>/packages/web/packages/, linked like toolkitPackages."
- [ ] **Step 8:** In `assemble_site_test.py`, add a helper `write_family_repo(site, repo, packages: dict[str, dict], globs=("./packages/*",))`. It writes `websites/external/<repo>/packages/web/pnpm-workspace.yaml` and one `packages/<dir>/package.json` per entry into the temp site. Then add these tests, each running the real assembler as the file's other tests do:
  - `test_repo_packages_link_a_sibling_repo_package`: the app `package.json` has `@adh-integrations/pane` → `link:` with the right relative path.
  - `test_repo_packages_refuse_an_unknown_repo` and `test_repo_packages_refuse_a_missing_package`: exit 2, with the message.
  - `test_transpile_packages_follow_sibling_links_and_peers`: pane has peers `@adh-integrations/hub-api` and `@adh-sdk/data`, and the site links both. `next.ts` names pane, hub-api, data and data's `workspace:` dependencies.
  - `test_sibling_workspace_globs_skip_negations_and_parents`.
  - `test_an_absent_adhfeatures_changes_nothing`: there is no adhfeatures directory. The output equals a run without the change's inputs, and there are no problems.
  - `test_a_package_defined_by_two_repos_is_refused`.
  - `test_an_unmet_sibling_peer_is_refused`: the message names the peer and `toolkitPackages`.
  - `test_adhsdk_peers_are_still_not_followed`: link `persona` only. `next.ts` does not gain `@adh-sdk/avatar` through persona's peer, and there is no peer problem.
- [ ] **Step 9:** Run `python3 -m py_compile` on both Python files. From `S`, `python3 -c "import json;json.load(open('site.schema.json'))"`. Commit and push.

### Task 3: generate `src/site/linked.ts`

**Depends on:** 2
**Files:**
- Modify: `S/tools/assemble_site.py`, `S/tools/assemble_site_test.py`

- [ ] **Step 1:** Beside the `src/site/next.ts` generation (`assemble_site.py:1270-1284`), add `linked_packages(package_json: bytes) -> list[str]`: the app `dependencies` whose spec starts with `link:` and whose name starts with a `FAMILY_SCOPES` prefix, sorted. Write `src/site/linked.ts` through the same `AppPlan.add` path, with the header comment `// Generated by assemble_site.py. Family packages this app links itself; every import of these resolves to the app's copy.` and `export const linkedPackages: readonly string[] = {ts(names)}`.
- [ ] **Step 2:** Tests:
  - `test_linked_packages_list_family_links_only`: a site `dependencies` entry `left-pad` → `link:../x` is absent; `@adh-sdk/site-template`, toolkit links and repo links are present, sorted.
  - `test_linked_ts_is_written_and_checked`: `--check` on a fresh output reports `src/site/linked.ts` until it is written.
- [ ] **Step 3:** `python3 -m py_compile` both files. Commit and push.

### Task 4: `frameLinkedAliases` and the skeleton's Next config

**Depends on:** 3
**Files:**
- Modify: `S/src/frame-next.ts`, `S/skeleton/next.config.ts`
- Create: `S/src/__tests__/frame-linked-aliases.test.ts`

- [ ] **Step 1:** In `frame-next.ts`, beside `frameWorkspaceRoot` (`:237`), export `frameLinkedAliases(appDir: string, linkedPackages: readonly string[], opts: { production: boolean })`. It returns `{ turbopack: Record<string, string | { browser: string; default: string }>, webpack(isServer: boolean): Record<string, string> }`, built once. It uses `node:fs` and `node:path` only. For each name:
  - `dir = realpathSync(join(appDir, 'node_modules', name))`. A missing entry throws `frameLinkedAliases: ${name} is not installed in ${appDir}/node_modules`.
  - Read `dir/package.json` `exports`. For each key, pick the target. Condition order: `development` (when not `production`), then `import`, then `default`; `types` is skipped. Recurse into nested condition objects. Record a `browser` target separately when present.
  - A key with `*`: list the files under the target's directory that match its pattern (recursively when the pattern's `*` spans a directory), and emit one concrete specifier per file.
  - Specifier `name` + key without its leading `.`.
  - `webpack(isServer)` keys: `${specifier}$` → the absolute file, using the `browser` target when `!isServer` and there is one.
  - Turbopack keys: the specifier → `./` + `relative(appDir, file)`, or `{ browser, default }` when a `browser` target exists.
- [ ] **Step 2:** In `skeleton/next.config.ts`:
  - import `frameLinkedAliases` from `@adh-sdk/site-template/next`, and `linkedPackages` from `./src/site/linked`;
  - after `WORKSPACE_ROOT` (`:15`), compute `const LINKED_ALIASES = frameLinkedAliases(APP_DIR, linkedPackages, { production: process.env.NODE_ENV === 'production' })`;
  - in the base config object (not inside `frameConfig`'s off-Vercel branch), set `turbopack: { resolveAlias: LINKED_ALIASES.turbopack }` and `webpack: (config, { isServer }) => { config.resolve.alias = { ...config.resolve.alias, ...LINKED_ALIASES.webpack(isServer) }; return config }`;
  - add a comment: a package linked from a sibling checkout resolves its family imports from its real path, so without this a second copy loads (design §3, spec lines 173-180).

  Check that `frameConfig`'s `turbopack: { ...config.turbopack, root }` keeps `resolveAlias`.
- [ ] **Step 3:** Write `frame-linked-aliases.test.ts` (vitest, `node` environment through `// @vitest-environment node`). In `beforeEach` it builds a temp app under `os.tmpdir()`: `node_modules/@adh-sdk/data` is a symlink to a temp package with:
  - `exports`: `"."` `{ types, development: './src/index.ts', import: './dist/index.js' }`;
  - `"./query"` likewise;
  - `"./components/*"` → `./src/components/*.tsx`, with two files;
  - `"./live"` `{ browser: { import: './dist/live.browser.js' }, default: './dist/live.js' }`.

  Its cases:
  - the development and production targets;
  - the wildcard keys, one per file;
  - every webpack key ends in `$`;
  - Turbopack values start with `./` and resolve inside the package's real path;
  - `./live` gives a `{ browser, default }` Turbopack value, and a client webpack map uses the browser file;
  - a name with no `node_modules` entry throws, naming it.
- [ ] **Step 4:** `abstractr check S/src/frame-next.ts`. Build and type-check (Global Constraints). Commit and push.

### Task 5: `@adh-sdk/site-template/vitest` and the single-copy proof

**Depends on:** 4
**Files:**
- Create: `S/src/frame-vitest.ts`, `S/src/__tests__/single-sdk-copy.test.ts`
- Modify: `S/package.json`, `S/tsup.config.ts`, `packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** Write `src/frame-vitest.ts`: `FAMILY_SCOPE_PATTERNS` and `frameVitestShared(linkedPackages)` exactly as the design's §4. Add a comment on why dedupe needs inlining: an external package is loaded by Node from its real path. Type the return as `UserConfig` from `vitest/config`, with type-only imports.
- [ ] **Step 2:** `tsup.config.ts`: add a fifth build for `src/frame-vitest.ts` with `platform: 'node'`, copying the `./next` entry's options. `package.json` `exports` gains `"./vitest"` with the same condition shape as `"./next"` (`types`, `development`, `import`/`default`). devDependencies gain `"vite": "^8.2.4"`, matching the workspace override.
- [ ] **Step 3:** Write `single-sdk-copy.test.ts` (node environment). The fixture in `os.tmpdir()`:
  - `app/node_modules/@adh-sdk/data` (copy A): `package.json` with `exports` `{ ".": "./index.js", "./query": "./query.js" }`; `index.js` `export const copy = 'A'; export const identity = {}`; `query.js` `export { copy } from './index.js'`.
  - `sibling/pane/` with `package.json` (`name @adh-integrations/pane`, `type: module`, `exports: './index.js'`, `peerDependencies: { '@adh-sdk/data': '*' }`), `index.js` re-exporting `copy`/`identity` from `@adh-sdk/data` and `copy as queryCopy` from `@adh-sdk/data/query`, and its own `node_modules/@adh-sdk/data` (copy B, the same files with `'B'`).
  - `app/node_modules/@adh-integrations/pane` → a symlink to `sibling/pane`.
  - `app/entry.js` imports both and exports `{ app: data, pane }`.

  Its cases:
  - **Control:** `createServer({ root: app, configFile: false, logLevel: 'silent', server: { middlewareMode: true } })`, then `ssrLoadModule('/entry.js')`. Expect `pane.copy === 'B'`.
  - **Shared:** the same with `mergeConfig` of `frameVitestShared(['@adh-sdk/data', '@adh-integrations/pane'])` minus its `test` key. Expect `pane.copy === 'A'`, `pane.queryCopy === 'A'` and `pane.identity === app.identity`.
  - **Aliases:** `frameLinkedAliases(app, ['@adh-sdk/data'], { production: true })`: every Turbopack and webpack value resolves under copy A's real path and none under `sibling/`.

  Close each server in `afterEach`. If this Vite version's SSR path has no `ssrLoadModule`, use `createServerModuleRunner(server.environments.ssr).import` instead, with the same assertions.
- [ ] **Step 4:** `abstractr check S/src/frame-vitest.ts --new`. From `packages/web`: `pnpm install`, then type-check and build (Global Constraints). Check that `dist/frame-vitest.js` and its `.d.ts` exist.
- [ ] **Step 5:** From `S`, run `python3 tools/assemble_site.py --site AW --check`. It must not exit 2 or 3. Compared with Task 1's baseline, the only new lines are `src/site/linked.ts` and `next.config.ts`. `git -C AW status --porcelain` is unchanged.
- [ ] **Step 6:** `cookr status` shows nothing new uncovered. Commit and push.

### Task 6: `build-site.py` builds sibling workspaces in family order

**Depends on:** 1
**Files:**
- Modify: `S/tools/build-site.py`, `S/tools/build-site_test.py`

- [ ] **Step 1:** Add `FAMILY_ORDER = ("adhintegrations", "adhfeatures")`. In `main` (`build-site.py:211`), order `peer_workspaces(...)`'s items by `(FAMILY_ORDER.index(name) if name in FAMILY_ORDER else len(FAMILY_ORDER), str(root))`. Here `name` is the checkout directory: the parent of the workspace root's `packages/web`, which is `root.parents[1].name`. The toolkit stays first.
- [ ] **Step 2:** In `build-site_test.py`, beside `test_a_peer_workspace_is_installed_and_built_after_the_toolkit` (`:154`), add `test_family_workspaces_build_adhintegrations_before_adhfeatures`. Two fake workspaces at `…/adhfeatures/packages/web` and `…/adhintegrations/packages/web` are linked as `@adh-features/x` and `@adh-integrations/y`. The recorded commands show the toolkit, then adhintegrations, then adhfeatures, then the site.
- [ ] **Step 3:** `python3 -m py_compile` both files. Commit and push.

### Task 7: temporaltoolkit desktop dedupes the family scopes

**Depends on:** none
**Files:**
- Create: `D/vitest.shared.ts`, `D/src/single-sdk-copy.test.ts`
- Modify: `D/vitest.config.ts`, `D/tsup.config.ts`, `D/package.json`, `packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** In `~/Development/projects/shared/temporaltoolkit`, run `proj wt create adh-split-phase-4` and work in the path it prints. From `packages/web`, run `pnpm install`, `pnpm --filter @whatsnow-toolkit/desktop run lint` and `run build` as the baseline.
- [ ] **Step 2:** Write `vitest.shared.ts`. It exports:
  - `FAMILY_SCOPE_PATTERNS` (the three regexes);
  - `familyPackages(manifest)`: the `dependencies` and `peerDependencies` keys with a family prefix, sorted;
  - `desktopShared(names)`: `{ resolve: { dedupe: names }, ssr: { noExternal: FAMILY_SCOPE_PATTERNS }, test: { server: { deps: { inline: FAMILY_SCOPE_PATTERNS } } } }`.

  Give it a comment: it mirrors `@adh-sdk/site-template/vitest`'s `frameVitestShared`, and desktop does not depend on site-template (design §6).
- [ ] **Step 3:** `vitest.config.ts` becomes `defineConfig(mergeConfig(desktopShared(familyPackages(pkg)), { test: { environment: 'node', include: ['src/**/*.test.{ts,tsx}'] } }))`, where `pkg` is `package.json` read with `readFileSync` and `JSON.parse`. The `test` options stay as they are today.
- [ ] **Step 4:** `tsup.config.ts`: add `/^@adh-sdk\//`, `/^@adh-integrations\//` and `/^@adh-features\//` to `external`, beside `react`. `package.json` devDependencies gain `"vite"`, at the same major as the version vitest ^4.1.12 resolves in this workspace (read it from `pnpm-lock.yaml`).
- [ ] **Step 5:** Write `src/single-sdk-copy.test.ts`. It uses the same fixture as site-template's Task 5 Step 3, inlined, since the two repos share no test helpers. It has a control case (pane sees `'B'`) and a shared case through `desktopShared(['@adh-sdk/data', '@adh-integrations/pane'])` (pane sees `'A'`, the identity is shared, and the subpath sees `'A'`). It also asserts that `familyPackages` on a manifest with `@adh-integrations/mail-ui` and `react` returns only mail-ui.
- [ ] **Step 6:** `abstractr check` on both new files with `--new`, and `cookr status` shows nothing new uncovered. From `packages/web`: `pnpm install`, then lint and build. If `tsc` does not cover `vitest.shared.ts` (it is outside `src/`), add it to `tsconfig.json`'s `include`. Commit and push.

### Task 8: notes and checklist

**Depends on:** 2, 3, 4, 5, 6, 7
**Files:**
- Modify (in adhintegrations, the worktree these docs live in): `docs/superpowers/plans/2026-12-03-adh-split-notes.md`, `docs/superpowers/plans/2026-12-03-adh-split.md`

- [ ] **Step 1:** Add a "Phase 4" section to the notes. It covers:
  - the two branches and their merge order (adhsdk first);
  - the new `repoPackages` key and the unmet-peer refusal, which Phase 7 sites will meet;
  - `@adh-sdk/site-template/vitest`, which each site merges in Phase 7;
  - the Turbopack server-alias risk, with the webpack fallback;
  - the Task 5 Step 5 `--check` result;
  - anything a task reported, such as a `ssrLoadModule` fallback or a `tsconfig` include.
- [ ] **Step 2:** Mark the Phase 4 items done in the checklist. Copy each design 💡 line that the checklist's assumptions do not already hold. Add a Phase 7 item if the notes found one, such as "wire `frameVitestShared` into each site's `app-root/vitest.config.ts`". Commit and push.
