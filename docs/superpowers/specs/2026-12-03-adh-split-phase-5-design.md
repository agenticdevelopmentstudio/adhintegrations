# adh-split Phase 5: the four web features move into adhfeatures

Parent spec: `docs/superpowers/specs/2026-12-03-three-repo-split-design.md`, in the web table at lines 117-127, the section "Web: a single copy of each `@adh-sdk` package" at lines 173-182, recipes at lines 187 and 198, conventions at lines 201-212, and rollout step 2 at line 220.
Checklist: `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 5, lines 67-80.

## Goal

Four packages build in adhfeatures' own pnpm workspace (`packages/web/`):

- `@adh-features/billing`, from `@adh-sdk/adh-billing`, including `./claim`;
- `@adh-features/products`, from `@adh-sdk/adh-products`;
- `@adh-features/site-homes`, from `@adh-sdk/adh-site-homes`, with all 49 subpath exports;
- `@adh-features/shipr`, from `@adh-sdk/shipr`, including `./sources.css`.

Their `@adh-sdk/*` and `@adh-integrations/pane` imports are peer dependencies. In the workspace those peers are satisfied through `link:` into the two submodules, `external/adhsdk` and `external/adhintegrations`.

**adhsdk is unchanged.** The checklist Goal says so (line 69). The spec's rollout copies the packages without editing adhsdk (line 220: "Scaffold it, then copy and rename the four web packages, which now import `@adh-integrations/pane`"), and adhsdk's copies are only frozen, then deleted in Phase 8 (line 219; checklist lines 113-121). This phase reads adhsdk and adhintegrations and changes none of their tracked files. The exception is ignored build output (`node_modules/`, `dist/`) inside both submodules, plus one local symlink inside adhintegrations' submodule. See "One copy of adhsdk".

Each package keeps its public exports (spec line 127). So a consumer moving in Phase 7 changes only the import specifier.

## What exists today

- **adhfeatures** (`~/Development/projects/shared/adhfeatures`, main `d7bb056`, remote `https://github.com/agenticdevelopmentstudio/adhfeatures.git`) is a scaffold. Evidence:
  - `README.md` is "# adhfeatures\n\nTBD.";
  - `.gitignore` is the same as adhintegrations' `.gitignore` lines 1-15;
  - `.claude/CLAUDE.md` lists the development type `python`, with Layout "TBD." and Build "TBD.";
  - there is no `.gitmodules`, `packages/` or `tools/` (`ls`).

  The repo is private and has no CI (spec line 57).
- **adhintegrations main** is `89cf69e` ("adhintegrations 0.1.4", after Phase 4's docs merged; it was `ebabc63` when this design was drafted), the same as `origin/main` (`git log`). It holds Phase 3's `core`, `hub-api`, `hub-mail`, `mail-ui` and `pane` (`git ls-tree main packages/web/packages/`). Its `external/adhsdk` is pinned to `5f0f2132a`, which is adhsdk main (`git ls-tree main external/adhsdk`). Its cookbook is format 2, id `e5c0d856-2aa0-45f3-b171-c548098fbdfb` (`cookbook/cookbook.json:7`). The pane recipe is `fe75c37d-af15-4409-8a51-fb9a8d87d88d` (`cookbook/index.json:1162`).
- **Phase 4** (adhsdk `site-template`, branch `adh-split-phase-4`) already knows adhfeatures:
  - `FAMILY_REPOS` (`assemble_site.py:67-70`) and `FAMILY_SCOPES` (`:72`) name all three repos and scopes;
  - `build-site.py:60` `FAMILY_ORDER` builds adhintegrations, then adhfeatures.

  So nothing in this phase changes Phase 4's tables.

## Where each package comes from

Source paths are under adhsdk at `ad3655a3e` (unchanged for these packages since `5f0f2132a`), in `packages/web/packages/` (`A` below).

| New package | Folder here | From | Files copied |
|---|---|---|---|
| `@adh-features/billing` | `packages/web/packages/billing` | `A/features/adh-billing` (`@adh-sdk/adh-billing` 0.1.1) | 30 = 14 src + 10 tests + 6 config |
| `@adh-features/products` | `packages/web/packages/products` | `A/features/adh-products` (0.1.1) | 17 = 7 src + 4 tests + 6 config |
| `@adh-features/site-homes` | `packages/web/packages/site-homes` | `A/adh-site-homes` (0.1.0) | 57 = `src/index.ts` + 52 under `src/sites/` + 4 config |
| `@adh-features/shipr` | `packages/web/packages/shipr` | `A/features/shipr` (0.1.0) | 73 = 41 src + 26 tests + 6 config |

How the counts were taken: `find <dir> -type f -not -path '*/node_modules/*' -not -path '*/dist/*'`, split into tests (`__tests__/` or `*.test.*`) and config. Config is `package.json`, `sources.css`, `tsconfig.json`, `tsconfig.build.json`, `tsup.config.ts` and `vitest.config.ts`. site-homes has no `sources.css`, no `vitest.config.ts` and no tests.

- **billing tests**, all under `src/__tests__/`: SetupPane, PriceSelect, format-price, billing-wire, parse-path, OfferDetail, warmBilling, feature-flags, PayersPane, BillingGroup.
- **products tests:** gamingSettingsPane, groups, topics, warm.
- **site-homes `src/sites/`** holds 49 site modules plus three helpers: `feature-panels.tsx`, `ProfilePersonas`, `ProfileProjects`. `src/index.ts` has 64 lines. `FLEET_HOME_SITE_IDS` starts at line 12 and `FleetHomeSiteId` is at line 64.

**The four are leaves.** `grep -lE '"@adh-sdk/<name>"'` over every adhsdk manifest finds:

- `adh-billing`, `adh-products` and `shipr` only in their own manifest and in site-homes';
- `adh-site-homes` only in its own.

`adh-registry` names site-homes only in comments (`registry.ts:275,950,996`, `registry.test.ts:1267`). This matches spec line 56.

**Declared deps equal the imports.** A Python scan of every `from '…'`/`import('…')` specifier against each `package.json` found no undeclared `@adh-sdk/*` import, apart from comment self-references. It found no relative import across package folders, and no exported name defined by two of the four.

## Renames

The regex `@adh-sdk/(integrations|adh-billing|adh-products|adh-site-homes|shipr)(?![\w-])` is replaced as follows:

| adhsdk | adhfeatures |
|---|---|
| `@adh-sdk/integrations` (and `/parse`, `/sources.css`) | `@adh-integrations/pane` (same subpaths; pane exports `.`, `./sources.css`, `./oauth-callback`, `./parse`, per `pane/package.json`) |
| `@adh-sdk/adh-billing` (and `/context`, `/parse`, `/claim`, `/sources.css`) | `@adh-features/billing` |
| `@adh-sdk/adh-products` (and `/topics`) | `@adh-features/products` |
| `@adh-sdk/adh-site-homes` | `@adh-features/site-homes` |
| `@adh-sdk/shipr` (and `/types`, `/client`) | `@adh-features/shipr` |

No package uses `@adh-sdk/data/integrations` (grep). The lookahead stops `@adh-sdk/integrations` from matching a longer name.

There are 56 rename sites (`grep -rnE` over the four source folders):

### billing (12)

`sources.css:1,8,17,24`; `package.json:2,51`; `tsup.config.ts:12` (a comment); `src/claim.ts:3`; `src/BillingGroup.tsx:5`; `src/index.ts:1,10`; the test `src/__tests__/BillingGroup.test.tsx:35` (`vi.mock('@adh-sdk/integrations', …)`).

### products (8)

`package.json:2,50`; `src/topics.ts:43`; `sources.css:1,8`; `src/ProductsFeature.tsx:52`; `src/index.ts:1,28`.

### site-homes (20)

`package.json:2,277,279,289,297`; `src/index.ts:5`; `src/sites/personas.tsx:126`; `src/sites/feature-panels.tsx:5,11,15,37`; `src/sites/shipr.tsx:5,21`; `src/sites/integrations.tsx:5,6`; `src/sites/billing.tsx:6,7,8`; `src/sites/products.tsx:5,18`.

### shipr (16)

`sources.css:1,8,31`; `package.json:2,46`; `src/index.ts:7`; `src/configure/ConnectionsDialog.tsx:6,95`; the tests `ConnectionsDialog.test.tsx:60,62`, `forgePrecache.test.tsx:54,56`, `ConfigureDialog.test.tsx:41,43` and `ShiprConsole.test.tsx:42,44` (`vi.mock` specifiers).

The `sources.css` comment that says the imported packages "are already `dependencies` here" now says "peers".

Proof the rename is complete: `grep -rnE '@adh-sdk/(integrations|adh-billing|adh-products|adh-site-homes|shipr)([^a-z-]|$)' packages/web/packages` prints nothing.

## Repo conventions

adhfeatures takes adhintegrations' conventions, which are adhsdk's as the spec gives them (lines 201-212):

- **`AGENTS.md`**, in the layout of adhintegrations' 103-line file: Purpose, Layout, Where to look first, Build entry points, Generated files, Conventions. Apple is listed as "none yet": spec line 84 says the `ADHFeatures` Xcode project has no Swift targets in v1.
- **`.claude/CLAUDE.md`** rewritten in the shape of adhintegrations' file:
  - development types python and typescript;
  - the Layout table;
  - Build/run, which names `tools/family_web.py` before the web build;
  - a Versioning (versionr) MANDATORY section copied from adhintegrations'.
- **`.gitignore`** gains `node_modules/`, `DerivedData/` and `*.xcodeproj`, as adhintegrations' `.gitignore:16-18`.
- **`.abstractr.json`**, **`.versionr.json`** (`versionr adopt`) and **`.cookr.json`** (`cookr adopt`). See the sections below.
- **`android/README.md`** and **`windows/README.md`**, which mark the platform slots (spec line 212; adhintegrations has the same pair).
- **`README.md`** replaces "TBD." with a short purpose and a pointer to `AGENTS.md`.

There is no `packages/apple/` in this phase. The spec gives `ADHFeatures` no Swift targets in v1 (line 84), so an XcodeGen project with no targets would generate an empty `.xcodeproj` (💡).

## Submodules

`.gitmodules` gets two entries:

```
[submodule "external/adhsdk"]
	path = external/adhsdk
	url = https://github.com/agenticdevelopmentstudio/adhsdk.git
[submodule "external/adhintegrations"]
	path = external/adhintegrations
	url = https://github.com/agenticdevelopmentstudio/adhintegrations.git
	ignore = dirty
```

The URLs are those in adhintegrations' `.gitmodules` and its `git remote -v`.

- `external/adhsdk` is pinned to adhsdk main `ad3655a3e` (Phase 4's merge). adhintegrations main `89cf69e` pins `5f0f2132a`, and this phase's adhintegrations branch moves its pointer to `ad3655a3e` (`20aaf48`), so once Phase 5 merges both repos pin the same adhsdk; Phase 4 changed only site-template and skeleton between the two (`git diff --stat 5f0f2132a ad3655a3e`), none of the packages this phase copies. `family_web.py` points adhintegrations' nested `external/adhsdk` at this one, so the build sees one adhsdk, and its report names both pins.
- `external/adhintegrations` is pinned to adhintegrations main `89cf69e`, which carries Phase 3's packages.

Both are added with `git submodule add`, then `git -C external/<x> checkout <sha>`. They are initialized **without `--recursive`**, so `external/adhintegrations/external/adhsdk` stays an empty, uninitialized directory.

## One copy of adhsdk

Spec line 179 says "the new repos' own tests have a single adhsdk of their own, so they need no alias". That does not hold for adhfeatures. adhintegrations' pane `link:`s `@adh-sdk/*` at `../../../../external/adhsdk/…` relative to itself (`pane/package.json` devDependencies), which inside adhfeatures is `external/adhintegrations/external/adhsdk`. That is the second copy spec line 178 names. Phase 4's design (line 25) foresaw the same thing for sites.

The fix is a link, not a second checkout. The new script `tools/family_web.py` (Python, modeled on `tools/adhsdk_web.py` in adhintegrations) does five things:

1. **It checks** that `external/adhsdk/packages/web/package.json` and `external/adhintegrations/packages/web/package.json` exist. If either is missing, it prints `{"error": "… run git submodule update --init external/<x>"}` and exits 2.
2. **It makes the nested path a symlink.** It replaces the empty `external/adhintegrations/external/adhsdk` directory with a symlink to `../../adhsdk`, so the pane's `link:` paths land in adhfeatures' own `external/adhsdk`.
   - An existing symlink with that target is accepted.
   - A nested checkout (a non-empty directory, or a `.git` file in it) is a refusal with exit 2, telling the user to `git submodule deinit external/adhintegrations/external/adhsdk` first.
3. **It builds adhsdk.** In `external/adhsdk/packages/web` it runs `pnpm install --frozen-lockfile`, then one `pnpm --filter '<pkg>...' … run build` over the 23 `@adh-sdk` packages the four packages and the pane peer on:
   - adh, adh-ecosystem-panes, adh-registries, adh-registry, adh-sites;
   - auth, authentication, crud, dashboards, data;
   - ecosystem-config, ecosystems, gamification, games, knowledgebases;
   - notebook, organizations, personas, projects, research;
   - resource, teams, ui.

   `crud` is the pane's peer (`pane/package.json`).
4. **It builds adhintegrations.** In `external/adhintegrations/packages/web` it runs `pnpm install --frozen-lockfile`, then `pnpm --filter @adh-integrations/hub-api... --filter @adh-integrations/pane... run build`. The pane's build runs `tsc` for its declarations (`build:types`), which needs adhsdk's `dist/` types, so step 3 comes first.
5. **It checks for one copy.** The realpath of `external/adhintegrations/packages/web/packages/pane/node_modules/@adh-sdk/data` must equal the realpath of `external/adhsdk/packages/web/packages/data`. If not, `"single_copy": false`, `ok` is false and the exit is 1.

It also reports, for information, the adhsdk commit that adhfeatures pins and the one adhintegrations' tree records (`git ls-tree HEAD external/adhsdk` inside the submodule), and whether they match.

Its stdout is one JSON object, as `adhsdk_web.py` (lines 18-22):

```
{"steps": [...], "symlink": "...", "single_copy": bool, "adhsdk_pins": {...}, "ok": bool}
```

Subprocess output goes to stderr. `--root` and `--version` work as in `adhsdk_web.py:59-69`. The script writes only:

- the ignored `node_modules/` and `dist/` in both submodules;
- the symlink.

The symlink is a typechange inside the adhintegrations submodule. The `ignore = dirty` entry keeps it out of adhfeatures' `git status`. Consumers will do the same through `build_shared_deps.py`, which builds adhsdk, then adhintegrations, then adhfeatures (spec line 182).

A reversal (💡) is to initialize the nested submodule and rely on Vitest `dedupe` of every family package name. That gives two copies on disk and depends on every name being listed.

## pnpm workspace

`packages/web/` copies adhintegrations' workspace root, with the name changed:

- **`package.json`:**
  - name `adhfeatures`, private, `packageManager pnpm@9.15.9`;
  - the scripts `build` (`pnpm -r --workspace-concurrency=1 run build`), `test` and `lint`;
  - devDependencies `@testing-library/jest-dom ^6.9.1`, `jsdom ^29.0.2`, `vitest ^4.1.11`;
  - engines node >=20, pnpm >=9;
  - adhintegrations' whole `pnpm.overrides` block.
- **`pnpm-workspace.yaml`:** `packages: ['./packages/*']`.
- **`.npmrc`:**
  - `auto-install-peers=true`;
  - `strict-peer-dependencies=false`;
  - `prefer-workspace-packages=true`;
  - `link-workspace-packages=true`.
- **`tsconfig.base.json`** and **`vitest.setup.ts`:** copied (jest-dom plus the ResizeObserver, localStorage and matchMedia shims).

**Presets.** `packages/web/packages/tsup.preset.ts` and `vitest.preset.ts` export adhsdk's names, `featureTsup`, `featureVitest` and `assertFeaturePackageDir`. So every per-package config copies with only its import path changed (💡).

- **`featureTsup(entry)`** has adhsdk's `features/tsup.preset.ts` settings: ESM, es2022, browser, sourcemap, clean, `dts: false`, bundle, splitting, `.js`, and `preserveDirectivesPlugin`. It keeps these external:

  ```
  /^react/, /^@adh-sdk\//, /^@adh-integrations\//, /^@adh-features\//, /^next\//, 'lucide-react'
  ```

  The two new scopes are kept external like `@adh-sdk`, as adhintegrations' `integrationTsup` does for its own scope.
- **`featureVitest({ passWithNoTests, setupFiles, dedupe })`** follows adhintegrations' `integrationVitest`:
  - jsdom, globals, `dir: 'src'`;
  - `setupFiles: ['../../vitest.setup.ts', ...setupFiles]`;
  - `resolve.dedupe` defaulting to `['react', 'react-dom']`;
  - `test.server.deps.inline: [/[\\/]external[\\/](adhsdk|adhintegrations)[\\/]/]`, so the linked sources go through Vite.

## Package layout and exports

| Package | exports (kept exactly) | tsup entries |
|---|---|---|
| billing | `.`, `./parse`, `./context`, `./claim`, `./sources.css` | `src/index.ts`, `src/parse-path.ts`, `src/useBillingContext.ts`, `src/claim.ts` |
| products | `.`, `./topics`, `./sources.css` | `src/index.ts`, `src/topics.ts` |
| site-homes | `.` plus 49 `./<site>` subpaths (50 keys) | the map `index` + `sites/<id>` for each of the 49 |
| shipr | `.`, `./types`, `./client`, `./sources.css` | `src/index.ts`, `src/types.ts`, `src/client.ts` |

Every export keeps adhsdk's conditions: `types` → `./dist/*.d.ts`, `development` → `./src/*`, `import` → `./dist/*.js`. `files` stays `[dist, sources.css]` (site-homes `[dist]`), and `sideEffects` stays `['**/*.css']`.

Per package:

- **Version:** 0.1.0, the Phase 3 precedent (💡).
- **Scripts:** build is `tsup && pnpm run build:types`, and `build:types` is `tsc --emitDeclarationOnly -p tsconfig.build.json`. lint is `tsc --noEmit` and test is `vitest run`.
  - `clean` becomes the cross-platform one-liner the pane uses, `node -e "require('node:fs').rmSync('dist', { recursive: true, force: true })"`, in place of `rm -rf dist`.
- **`tsconfig.json`:**
  - the feature packages go from `../../../tsconfig.base.json` to `../../tsconfig.base.json`, one level shallower here;
  - site-homes keeps `../../tsconfig.base.json` and gains the test exclude the others have (💡).
- **`tsup.config.ts`:**
  - the feature packages import from `'../tsup.preset'` in place of adhsdk's `'../tsup.preset'` (features), a path that does not change;
  - site-homes changes `'../features/tsup.preset'` to `'../tsup.preset'`.
  - The comment at billing's `tsup.config.ts:12` names `@adh-integrations/pane`.
- **`vitest.config.ts`:**
  - products and shipr use `featureVitest()`;
  - billing uses `featureVitest({ setupFiles: ['./src/test/vitest-setup.ts'] })`, see below;
  - site-homes gains `featureVitest()` and a `test` script for the new exports test.

## Dependencies

| Package | peerDependencies | dependencies | devDependencies |
|---|---|---|---|
| billing | `@adh-integrations/pane ^0.1.0`; `@adh-sdk/auth ^0.1.2`, `data ^0.1.8`, `resource ^0.1.0`, `ui ^0.1.3`; next >=15, react ^19.0.0, react-dom ^19.0.0 | `lucide-react ^1.16.0` | a `link:` for each peer above; adhsdk's dev list (types, testing-library, tsup, typescript, `esbuild-plugin-preserve-directives`, next, react, react-dom) |
| products | pane; `@adh-sdk/adh ^0.2.2`, `adh-ecosystem-panes ^0.1.2`, `adh-sites ^0.1.2`, `auth ^0.1.2`, `authentication ^0.1.1`, `data ^0.1.8`, `ecosystem-config ^0.1.2`, `ecosystems ^0.1.3`, `gamification ^0.1.1`, `games ^0.1.1`, `resource ^0.1.0`, `ui ^0.1.3`; next/react/react-dom | `lucide-react ^1.16.0` | as billing |
| shipr | as billing | `lucide-react ^1.16.0` | as billing |
| site-homes | `@adh-features/billing`, `products`, `shipr` `^0.1.0`; pane; `@adh-sdk/adh`, `adh-ecosystem-panes`, `adh-registries ^0.1.1`, `adh-registry ^0.1.2`, `auth`, `authentication`, `dashboards ^0.1.1`, `data`, `ecosystems`, `games`, `gamification`, `knowledgebases ^0.1.0`, `notebook ^0.1.1`, `organizations ^0.1.3`, `personas ^0.1.1`, `projects ^0.1.1`, `research ^0.1.1`, `resource`, `teams ^0.1.2`; next/react/react-dom | none | the three `@adh-features/*` as `workspace:*`; a `link:` for each other family peer; adhsdk's site-homes dev list |

Every peer range is the caret of the version at the pin (each package's `package.json` at `ad3655a3e`). This is the Phase 3 💡 on peer ranges, applied to new names. Where the table gives no version, the version is the one given earlier in the table.

`link:` paths start with `../../../../`, which is the repo root:

- `external/adhsdk/packages/web/packages/<dir>`, where `<dir>` is `features/<name>` for feature packages (for example `features/ecosystems`). Top-level ones are `adh`, `adh-registry`, `auth`, `crud`, `data`, `resource` and `ui`, and `ls` on the pin settles each one.
- `external/adhintegrations/packages/web/packages/pane`.

A sibling is a peer plus `workspace:*` in devDependencies, as the pane does with hub-api (Phase 3 💡).

### How the families resolve

- adhfeatures' packages reach `@adh-sdk/*` through their own `node_modules` links into `external/adhsdk`.
- They reach `@adh-integrations/pane` through a link into `external/adhintegrations`.
- The pane's own `@adh-sdk/*` links resolve through the symlink to the same `external/adhsdk` directories. Vite resolves real paths, so a module has one id.

`family_web.py`'s single-copy check proves this on disk.

### One React in the tests

The pane's React comes from adhintegrations' install, and billing's from adhfeatures'. `featureVitest` dedupes `react` and `react-dom` by default, as Phase 3's preset does.

### billing's test setup

adhsdk's billing config points `setupFiles` at `../../data/vitest-setup.ts`, which clears the module-scope QueryClient. Here that becomes a local `src/test/vitest-setup.ts` with `afterEach(() => getToolkitQueryClient().clear())`, importing `getToolkitQueryClient` from `@adh-sdk/data/query`. This is the Phase 3 pane precedent (💡).

## Tiers (`.abstractr.json`)

`{ "version": 1, "rules": { "unmapped_path": "warn" }, "tiers": [...] }`, in the shape of adhintegrations' file:

| Tier | paths | depends_on | holds |
|---|---|---|---|
| `web-toolchain` | `packages/web/packages/tsup.preset`, `packages/web/packages/vitest.preset`, `packages/web/tsconfig.base`, `packages/web/vitest.setup` | none | presets (`shared: false`) |
| `web-features-billing` | `packages/web/packages/billing/` | web-toolchain | `@adh-features/billing` (shared) |
| `web-features-products` | `packages/web/packages/products/` | web-toolchain | `@adh-features/products` (shared) |
| `web-features-shipr` | `packages/web/packages/shipr/` | web-toolchain | `@adh-features/shipr` (shared) |
| `web-features-site-homes` | `packages/web/packages/site-homes/` | web-features-billing, web-features-products, web-features-shipr, web-toolchain | `@adh-features/site-homes` (shared) |
| `web-workspace` | `packages/web/` | web-toolchain | workspace root files |
| `repo-tools` | `tools/` | none | `family_web.py` and its test |
| `repo-docs` | `docs/`, `AGENTS.md`, `README.md` | none | docs |
| `repo-meta` | `.claude/`, `.gitignore`, `.gitmodules`, `.npmrc`, `.abstractr.json`, `.versionr.json`, `.cookr.json`, `VERSION`, `android/`, `windows/` | none | repo config |
| `component-recipes` | `cookbook/` | none | recipes |
| `vendored-family` | `external/` | none | OPAQUE: the adhsdk and adhintegrations submodules (💡 on the name) |

The `@adh-sdk` and `@adh-integrations` imports are external package names, not paths in this repo. So no tier depends on `vendored-family`, as adhintegrations' tiers do not depend on `vendored-adhsdk`.

## Recipes

None of the four has a package recipe today (spec line 198; no `.cookr.json` root for any of them in adhsdk, by grep). One adhsdk recipe touches products: `adh/hub/product-admin/product-admin-site` (`2cb51edd-84c5-448a-a5dc-134d3f8b6c1c`, ingredient) claims `packages/web/packages/features/adh-products/src/topics.ts` (adhsdk `cookbook/index.json:4530`). That claim stays in adhsdk until Phase 8. The new products recipe relates to it as `eb43aec5-c57d-48c2-acc5-f3ebae99aec1/2cb51edd-84c5-448a-a5dc-134d3f8b6c1c`.

- **The cookbook.** `cookr adopt --rdid adhfeatures --dependency external/adhsdk/cookbook --dependency external/adhintegrations/cookbook` writes:
  - `.cookr.json`;
  - `cookbook/cookbook.json` with a new UUID and both dependencies (spec line 187);
  - `cookbook/index.json`.

  adopt merges additions and refuses a conflict (cookr `adopt.py:85-104`).
- **One recipe per package,** the way Phase 3 wrote `mail-ui` and `pane`:
  1. `cookr adopt --rdid adhfeatures --root packages/web/packages/<n>/src:web:ui:features/<n>`. The root folder must exist first (`adopt.py:61-62`).
  2. `cookr prompt extract --tier features/<n> --out-dir <scratch>`.
  3. A writer subagent (`claude-sonnet-4-6`) on the brief, then the brief's verify pass in a second subagent.
  4. `cookr convert`, `cookr update`, `cookr implements <n> packages/web/packages/<n>/src/ --platform web`, then `cookr confirm <n> --platform web`.
- **Relations:**
  - billing, products and shipr relate to `e5c0d856-2aa0-45f3-b171-c548098fbdfb/fe75c37d-af15-4409-8a51-fb9a8d87d88d`, the pane;
  - products also relates to the product-admin-site recipe above;
  - site-homes relates to the three new recipes.
- **No `ignore`.** `.cookr.json` gets no `ignore` entries. adopt writes an empty one (`cookbook_engine/repoconfig.py`), cookr has no `ignore` command, and directory claims cover the tests (💡).

## Versioning (`.versionr.json`)

- **The repo product.** `versionr adopt` (no arguments, versionr 0.4.4) writes `.versionr.json` and `VERSION` with `{"name": "adhfeatures", "path": ".", "version": {"format": "version_file", "file": "VERSION"}}`, as adhintegrations' first product.
- **The packages.** Once the four folders exist, `versionr --json init --dry-run --force` prints their entries. The four `package_json` entries are added exactly as printed:

  ```
  {"name": "billing", "path": "packages/web/packages/billing", "version": {"format": "package_json", "file": "packages/web/packages/billing/package.json"}}
  ```

  products, site-homes and shipr follow the same shape. The workspace root (`adhfeatures`, at `packages/web`) is left out, as in the Phase 3 💡: its name collides with the repo product.
- **No Apple product,** since there is no Xcode project (💡).

`versionr check` and `versionr show` confirm the entries. No version is bumped.

## Tests

The tests that move run unchanged except for specifiers:

- **billing:** 10 files. The `vi.mock` in `BillingGroup.test.tsx:35` is renamed.
- **products:** 4 files.
- **shipr:** 26 files. The 8 `vi.mock` lines across four files are renamed. `dialogButtonFloor.test.ts` reads files local to the package only.

New tests:

- **`billing/src/__tests__/exports.test.ts`:**
  - `package.json`'s `exports` maps `./parse`, `./context`, `./claim` and `./sources.css` to source files that exist;
  - importing `../claim`, `../parse-path` and `../useBillingContext` yields defined exports.
- **`shipr/src/__tests__/exports.test.ts`:**
  - `./types`, `./client` and `./sources.css` map to files that exist;
  - `sources.css` `@import`s `@adh-integrations/pane/sources.css` and no `@adh-sdk/integrations`.
- **`products/src/__tests__/exports.test.ts`:** `./topics` maps to `src/topics.ts`, and its import yields the topics export.
- **`site-homes/src/__tests__/exports.test.ts`:** four lists name the same 49 ids:
  - `FLEET_HOME_SITE_IDS` (`src/index.ts:12`);
  - `package.json`'s subpath keys, minus `.`;
  - the `sites/<id>` keys in `tsup.config.ts`, read as text;
  - `src/sites/*.tsx` minus the three helpers.

  This is the invariant the tsup comment states and nothing checks today. It backs the checklist's "every subpath export".
- **`tools/family_web_test.py`** (unittest, `subprocess` mocked, a temp root). It checks:
  - the commands, their `cwd` and the 23 filters;
  - exit 2 for each missing submodule;
  - that an empty nested directory becomes the symlink;
  - that a correct symlink is accepted;
  - that a nested checkout is refused;
  - that a mismatched realpath gives `single_copy: false` and exit 1;
  - that a failing install skips the builds;
  - that an `OSError` is recorded with `exit: null`;
  - `--version`.

This phase writes the tests and runs none (Phase 9 runs them). Builds and `tsc` run.

## Proof

- `python3 tools/family_web.py` prints `"ok": true` and `"single_copy": true`.
- `cd packages/web && pnpm install`.
- For each of the four packages, `pnpm --filter @adh-features/<n> run lint` (`tsc --noEmit`, which type-checks the new tests) and `run build`. Then `pnpm -r build` exits 0.
- The rename grep prints nothing.
- `git -C external/adhsdk status --porcelain` is empty. `git -C external/adhintegrations status --porcelain` shows only the `external/adhsdk` typechange.
- `abstractr map` lists the tiers, and `abstractr check <file> --new` is clean on each new file.
- `versionr check`.
- `cookr validate` passes, and `cookr status` shows 0 uncovered under the four `src/` roots.
- `python3 -m py_compile tools/family_web.py tools/family_web_test.py`.

## Risks

- **Two `@types/react` copies in `tsc`.** The pane's `.d.ts` resolves React types from adhintegrations' `node_modules`. If `tsc` reports a React type mismatch, the fallback is the Phase 3 `paths` entry for `react` and `@types/react` in the package's `tsconfig.json`.
- **The symlink in place of a gitlink.**
  - `git submodule update --init --recursive` in adhfeatures would try to check out the nested submodule over the symlink.
  - `CLAUDE.md` and `AGENTS.md` say not to recurse, and `family_web.py` refuses a nested checkout, naming the fix.
  - `ignore = dirty` hides the typechange from the superproject's status. It does not hide it inside the submodule.
- **Pin drift.** If adhfeatures' `external/adhsdk` and adhintegrations' recorded pin diverge, the pane builds against adhfeatures' copy. `family_web.py` reports both pins. Keeping them equal is a Phase 7 consumer step (spec line 233 bumps consumers together).
- **Sites (Phase 7).** `build-site.py` installs adhfeatures' workspace under `websites/external/adhfeatures`, where adhfeatures' own `link:` devDependencies point into `external/…`, and the site checkout does not initialize those submodules. Phase 4's `build-site.py:225-231` runs a filtered `pnpm install --frozen-lockfile`. Whether a `link:` to a missing directory fails that install is Phase 7's to prove. The same holds for adhintegrations' pane today.
- **site-homes' peer list.** site-homes now peers about 23 family packages. Phase 4's unmet-peer refusal (`assemble_site.py:1199-1222`) makes every site that links it, adhmarketing among them, list them all in `toolkitPackages`/`repoPackages.<repo>`. This is noisy but explicit.
- **`sources.css` chains.** `@import "@adh-integrations/pane/sources.css"` and `@adh-sdk/*` CSS resolve from the package's real path. That is the same exposure the pane has today. The Tailwind `@source` paths are relative and copied unchanged.
- **The adhsdk product-admin recipe** keeps claiming products' `topics.ts` until Phase 8.
- **pnpm on PATH is 12.14.0,** against `packageManager` 9.15.9. Phase 3 accepted this (master checklist 💡). The lockfile is v9.

## Decisions taken as assumptions

- 💡 Phase 5: adhfeatures gets one adhsdk by replacing the uninitialized `external/adhintegrations/external/adhsdk` with a symlink to `../../adhsdk`, made by `tools/family_web.py`, and `.gitmodules` sets `ignore = dirty` on `external/adhintegrations`. Spec line 179's "no alias" does not hold for adhfeatures, because the pane links `@adh-sdk` through its own nested path. A reversal initializes the nested submodule and dedupes every family package name in Vitest.
- 💡 Phase 5: `tools/family_web.py` installs and builds both submodules' web workspaces (23 `@adh-sdk` packages, then `@adh-integrations/hub-api` and `pane`), writing only ignored output and the symlink, and checks the single copy by realpath. A reversal lists both submodules' package globs in `pnpm-workspace.yaml` and drops the script.
- 💡 Phase 5: both submodules are pinned to their mains at plan time, adhsdk `ad3655a3e` and adhintegrations `89cf69e`; adhintegrations' own pin (`5f0f2132a`) differs only in site-template and skeleton, and `family_web.py` builds against the one top-level copy. A reversal is a submodule pointer move.
- 💡 Phase 5: the presets keep adhsdk's names (`featureTsup`, `featureVitest`, `assertFeaturePackageDir`), with `@adh-integrations` and `@adh-features` added to the externals and the Vitest inline pattern covering both submodules. This does not contradict the Phase 1 naming, which is adhintegrations'. A reversal renames three exports and four config imports.
- 💡 Phase 5: package folders are short (`billing`, `products`, `site-homes`, `shipr`) and flat under `packages/web/packages/`, with no `features/` level. A reversal moves four folders and three tsconfig paths.
- 💡 Phase 5: every `@adh-sdk/*` and `@adh-integrations/pane` dependency becomes a peer with the caret of the pinned version, satisfied by `link:` devDependencies; `lucide-react` stays a dependency. A reversal moves lines between blocks.
- 💡 Phase 5: site-homes peers billing, products and shipr with `workspace:*` devDependencies, as the pane does hub-api. A reversal moves three lines.
- 💡 Phase 5: every package starts at 0.1.0. A reversal is a version string.
- 💡 Phase 5: billing's test setup is a local `src/test/vitest-setup.ts`, not a path into the submodule. A reversal points `setupFiles` at `../../../../external/adhsdk/packages/web/packages/data/vitest-setup.ts`.
- 💡 Phase 5: site-homes gains a `vitest.config.ts`, a `test` script, the tsconfig test exclude and an exports test it did not have. A reversal deletes the test and the config.
- 💡 Phase 5: `clean` uses the `node -e` `rmSync` one-liner, as the pane does, in place of `rm -rf dist`. A reversal is one script string.
- 💡 Phase 5: no `packages/apple/` and no Xcode versionr product, since `ADHFeatures` has no Swift targets in v1 (spec line 84). A reversal adds an XcodeGen `project.yml` when a target appears.
- 💡 Phase 5: the opaque tier for `external/` is named `vendored-family`, because it holds two repos. A reversal renames one tier.
- 💡 Phase 5: one new recipe per package (`features/billing`, `features/products`, `features/site-homes`, `features/shipr`), written from `cookr prompt extract --tier` briefs, with cross-cookbook relations to the pane and to adhsdk's product-admin-site. A reversal is `cookr` removing a recipe and its root.
- 💡 Phase 5: `.cookr.json` gets no `ignore` entries; directory claims cover the tests. A reversal is a `cookr adopt` with ignores, once cookr offers it.
- 💡 Phase 5: `.versionr.json` lists the four packages and the repo product, and leaves out the `packages/web` workspace root. A reversal deletes one entry.
- 💡 Phase 5: the "Tests written" item is marked on tests that are written and type-checked but not run, as in Phase 4. A reversal sets the item back to ⬜ until a run.

## Open questions

None. Every choice above is reversible in a few lines, and none blocks a later phase.
