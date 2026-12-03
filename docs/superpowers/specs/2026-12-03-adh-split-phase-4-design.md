# adh-split Phase 4: a single copy of adhsdk for web consumers

Parent spec: `docs/superpowers/specs/2026-12-03-three-repo-split-design.md`. The relevant parts are the section "Web: a single copy of each `@adh-sdk` package" (lines 173-180), the `toolkit_packages` note (line 50), the build order (line 182) and the choice of alias syntax, which the spec leaves to the builder (line 253).
Checklist: `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 4, lines 55-65.

## Goal

A site or package that links packages from adhintegrations or adhfeatures loads one copy of each `@adh-sdk` package. Its generated `transpilePackages` names the new packages.

The work lands in two repos, each on its own branch `adh-split-phase-4`, created with `proj wt create adh-split-phase-4` in that repo. Each repo merges on its own:

- **adhsdk.** All of the work is in `packages/web/packages/site-template`:
  - `tools/assemble_site.py` and `site.schema.json`;
  - `src/frame-next.ts`, plus a new `src/frame-vitest.ts` published as `./vitest`;
  - `skeleton/next.config.ts`;
  - `tools/build-site.py`.
- **temporaltoolkit:** `packages/web/packages/desktop`, in its `vitest.config.ts` and `tsup.config.ts`, plus one test.

adhintegrations changes only in its docs: these two files, the notes and the checklist. No consumer changes in this phase. Phase 7 bumps each consumer's adhsdk submodule, wires the site-owned Vitest configs and repoints the imports.

## Why there are two copies today

A site links `@adh-integrations/pane` from `websites/external/adhintegrations/packages/web/packages/pane`. A bundler or Node follows that link to its real path. From there, pane's `import '@adh-sdk/data'` resolves through `pane/node_modules/@adh-sdk/data`. That entry is pane's devDependency link into adhintegrations' own `external/adhsdk` (Phase 3, pane `package.json` devDependencies `link:../../../../external/adhsdk/...`). The site's own `@adh-sdk/data` lives in `websites/external/adhsdk`, which is a second checkout. That gives two copies, two React Query contexts and two toolkit query clients.

adhfeatures will carry its own `external/adhintegrations`, so the same mechanism would also give two copies of `@adh-integrations/pane`. For that reason the fix covers all three family scopes, not only `@adh-sdk`.

adhfeatures exists today only as an initial scaffold (commit `d7bb056`: `README.md` "TBD.", `.gitignore`, `.claude/CLAUDE.md`). It has no `packages/web` and no manifests. Everything here treats it as optional: when its checkout or manifests are missing, the result is "nothing to add", never an error.

## What exists today

### Generated config (adhsdk site-template)

- `tools/assemble_site.py:60`: `SITE_TOOLKIT = Path("websites/external/adhsdk/packages/web/packages")`. This is the toolkit's place relative to the site repo.
- `assemble_site.py:991-1032` (`plan_package`):
  - links each `site.json` `toolkitPackages` entry as `"link:" + relpath(site / SITE_TOOLKIT / dir, app)`;
  - refuses an entry that has no `web/packages/<dir>/package.json` ("is not a package under …");
  - copies site `dependencies` verbatim and refuses one that names a template dependency.
- `assemble_site.py:1045-1082`, the code this phase changes:

  ```python
  WORKSPACE_MANIFEST_GLOBS = ("*/package.json", "features/*/package.json")

  def workspace_manifests(web: Path) -> dict[str, dict]:
      manifests = {}
      paths = {path for pattern in WORKSPACE_MANIFEST_GLOBS for path in (web / "packages").glob(pattern)}
      for manifest in sorted(paths):
          data = json.loads(manifest.read_text())
          manifests[data["name"]] = data
      return manifests

  def toolkit_packages(package_json: bytes, web: Path) -> list[str]:
      app_deps = json.loads(package_json)["dependencies"]
      manifests = workspace_manifests(web)
      names: set[str] = set()
      pending = [name for name, spec in app_deps.items() if spec.startswith("link:")]
      pending.append(json.loads((PACKAGE / "package.json").read_text())["name"])
      while pending:
          name = pending.pop()
          if name in names:
              continue
          names.add(name)
          deps = manifests.get(name, {}).get("dependencies", {})
          pending.extend(dep for dep, spec in deps.items() if spec.startswith("workspace:"))
      return sorted(names)
  ```

  The walk reads only adhsdk's manifests. It follows only `workspace:` specs in `dependencies`. It never sees a peer.
- `assemble_site.py:1268-1284` writes `src/site/next.ts` with `nextSite` and `export const transpilePackages: readonly string[] = [...]`.
- `assemble_site.py:694-714` (`AppPlan.add`) refuses a path that two sources both write.
- `skeleton/next.config.ts:9` gives `APP_DIR = fileURLToPath(new URL('.', import.meta.url))`.
  - Lines 40-75 build the config: `frameConfig` adds `turbopack: { ...config.turbopack, root: WORKSPACE_ROOT }` off Vercel, and the default export sets `transpilePackages: [...transpilePackages]` (line 75).
  - There is no alias and no `webpack` hook.
- The skeleton has no Vitest config. Its `test` script is `node --test`.
- Sites own their Vitest config. adhubwebsite's `site/app-root/vitest.config.ts:59-119` is the existing pattern:
  - `REACT_DEDUP_DEPS = [/^@adh-sdk\//, 'lucide-react', …]`;
  - `resolve.alias` for react/react-dom/next;
  - `resolve.dedupe: ['react','react-dom','use-sync-external-store']`;
  - `ssr.noExternal` and `test.server.deps.inline` both set to `REACT_DEDUP_DEPS`.

  It inlines `@adh-sdk/*`, but it does not dedupe them.
- `tools/build-site.py`:
  - `:57-80` `toolkit_packages` refuses a site link into another adhsdk checkout;
  - `:92-112` `peer_workspaces` groups the site's other `link:` targets by pnpm workspace root, iterating `sorted(deps)`;
  - `:211` builds `{TOOLKIT: …, **peer_workspaces(…)}`.

  The toolkit therefore builds first. The peer workspaces then build in name order, so `@adh-features/*` would sort ahead of `@adh-integrations/*`.

### temporaltoolkit desktop

`packages/web/packages/desktop` (`@whatsnow-toolkit/desktop`) has no `@adh-sdk` dependency today:

- its `vitest.config.ts` is `{ test: { environment: 'node', include: ['src/**/*.test.{ts,tsx}'] } }`;
- `tsup.config.ts` keeps `react` external.

In Phase 7 it takes `@adh-integrations/mail-ui` and drops its own model and view. This phase prepares its config so that change loads one copy.

## Design

### 1. `toolkit_packages` follows the new repos' manifests

There is one table of sibling repos, relative to the site repo, beside `SITE_TOOLKIT`:

```python
FAMILY_REPOS = {
    "adhintegrations": Path("websites/external/adhintegrations/packages/web"),
    "adhfeatures": Path("websites/external/adhfeatures/packages/web"),
}
FAMILY_SCOPES = ("@adh-sdk/", "@adh-integrations/", "@adh-features/")
```

- **Linking.** `site.json` gains `repoPackages`, an object that maps a `FAMILY_REPOS` key to a list of package directories under that repo's `packages/web/packages/`. It uses the same pattern as `toolkitPackages`. `plan_package` links each entry as `link:` + the relative path from the app to `site / FAMILY_REPOS[repo] / "packages" / dir`.
  - An unknown repo key is refused.
  - A named package with no `package.json` is refused, with the same wording as the toolkit refusal.
  - The schema gains the property and its description.
- **Manifests.** `workspace_manifests` reads adhsdk's packages exactly as today. It then reads each repo under `site / FAMILY_REPOS[repo]` whose `pnpm-workspace.yaml` exists, through that file's `packages:` globs.
  - A small stdlib line parser reads the block list under `packages:`. It strips quotes and skips `!` negations and any glob that leaves the workspace (`..`).
  - A repo that is not mounted contributes nothing. This is how adhfeatures stays optional.
  - Each manifest is keyed by package name, along with the directory it came from.
  - A package name that two repos both define is a refusal, which names both paths.
- **The walk.** It starts as today: the app's `link:` dependencies plus site-template. For each name it follows:
  - `dependencies` whose spec starts with `workspace:` or `link:`;
  - `peerDependencies` that have a family manifest, but only when the package itself came from a `FAMILY_REPOS` repo.

  Peers are followed because `@adh-integrations/*` and `@adh-features/*` reach `@adh-sdk/*` only through peers. Without them, `transpilePackages` would miss the adhsdk sources pane imports. Names without a manifest (`next`, `react`) are not followed.

  adhsdk's own packages keep today's rule. Five of them declare `@adh-sdk` peers: `persona`, `features/bitbag`, `features/registry`, `registry-profile` and `site-renderer`. Inside one adhsdk checkout those peers already resolve to the same files. Following them would change today's sites' `transpilePackages`, which this phase must not do.
- **An unmet family peer is refused.** Suppose a package from a `FAMILY_REPOS` repo declares a peer in a family scope, and the app does not link that peer itself. Then `plan_package` reports a problem: `<package> needs peer <peer>; add it to toolkitPackages` (or to `repoPackages.<repo>`). One copy needs the app to own the copy every linked package resolves to. A peer that nothing links has no copy to point at, so the build would fall back to the linked package's own dev link, which is the second copy.

### 2. A generated list of the packages the app links itself

The assembler writes `src/site/linked.ts`:

```ts
// Generated by assemble_site.py. Family packages this app links itself; every import of these resolves to the app's copy.
export const linkedPackages: readonly string[] = ["@adh-integrations/pane", "@adh-sdk/data", …]
```

The list is the app `dependencies` whose spec is `link:` and whose name starts with a `FAMILY_SCOPES` prefix, including `@adh-sdk/site-template`, sorted. It is its own file, so a site's Vitest config can import it without the Next-only `nextSite` data. `next.ts` keeps `transpilePackages`.

### 3. Next: one alias map for Turbopack and webpack

`@adh-sdk/site-template/next` gains `frameLinkedAliases(appDir, linkedPackages, { production })`. It returns `{ turbopack, webpack(isServer) }` alias maps.

- For each name, it reads `realpath(appDir/node_modules/<name>)/package.json` `exports`. Every adhsdk package has an `exports` map, and Phase 3 packages copy theirs. For each export key it picks a target:
  - the `development` target when not `production`, else `import`, else `default`;
  - nested conditions (for example `@adh-sdk/adh` `./live-build-identity`) are walked with the same order;
  - `types` is skipped.
- **Wildcard keys** (`./components/*` and the like in `ui`, `messaging`, `chat`, `persona`, `themes`, `status-web`, `adh-site-config`) are expanded into one entry per matching file on disk, so neither bundler's wildcard syntax is relied on.
- **Values are absolute paths into the app's copy.** Turbopack gets them as `./`-relative paths from `appDir`, the documented form. A `browser` target becomes Turbopack's `{ browser, default }` conditional.
- **Keys.** Webpack keys are exact (`name$`, `name/sub$`), since a plain webpack alias key is a prefix match and would rewrite `@adh-sdk/data/query` into `<file>/query`. Turbopack keys are exact strings.
- **Skeleton wiring.** `skeleton/next.config.ts` imports `linkedPackages` from `./src/site/linked`. It sets the map in the base config, not inside the off-Vercel `frameConfig` branch, so Vercel builds dedupe too:
  - `turbopack: { resolveAlias: aliases.turbopack }`. `frameConfig`'s `root` merge keeps it, through its existing `...config.turbopack` spread.
  - `webpack: (config, { isServer }) => { Object.assign(config.resolve.alias ??= {}, aliases.webpack(isServer)); return config }`.

The function is pure apart from reading manifests and listing directories. It lives in `frame-next.ts`, beside `frameWorkspaceRoot`, in the `web-site-template` tier.

### 4. Vitest: one shared fragment

`@adh-sdk/site-template/vitest` is a new export: `src/frame-vitest.ts`, built by tsup as a `node` entry like `./next`. It exports:

```ts
export const FAMILY_SCOPE_PATTERNS = [/^@adh-sdk\//, /^@adh-integrations\//, /^@adh-features\//]
export function frameVitestShared(linkedPackages: readonly string[]) {
  return {
    resolve: { dedupe: [...linkedPackages] },
    ssr: { noExternal: FAMILY_SCOPE_PATTERNS },
    test: { server: { deps: { inline: FAMILY_SCOPE_PATTERNS } } },
  }
}
```

- `resolve.dedupe` resolves each listed bare import, and its subpaths, from the project root through the package's `exports`. That root is the app, so an import from pane's real path lands on the app's copy.
- Inlining is what makes Vite resolve those imports at all. An external package is loaded by Node, which resolves from the real path.

Sites merge the fragment into their own `app-root/vitest.config.ts` with `mergeConfig`. The skeleton ships no Vitest config: a site's own `app-root/vitest.config.ts` would collide with it (`AppPlan.add`, `assemble_site.py:694-714`). Wiring adhubwebsite and the other sites happens in Phase 7, beside their repointing.

### 5. Build order for sibling workspaces

`build-site.py` orders `peer_workspaces` by `FAMILY_ORDER = ("adhintegrations", "adhfeatures")`, matched on the workspace root's checkout directory name, with other workspaces after them in name order. The toolkit stays first. This matches spec line 182 (adhsdk, then adhintegrations, then adhfeatures). It does not depend on how `@adh-features` and `@adh-integrations` happen to sort.

### 6. temporaltoolkit desktop

The desktop package does not depend on site-template, and taking it on would pull the whole Next site frame into a toolkit package. Its `vitest.config.ts` therefore declares the same fragment locally, in about 10 lines:

- `resolve.dedupe` lists the family packages desktop declares, read from its own `package.json` `dependencies` and `peerDependencies` with the three scope prefixes. Today that list is empty, so the config is a no-op until Phase 7 adds mail-ui.
- `server.deps.inline` holds the three scope patterns.
- `ssr.noExternal` holds the same patterns.

`tsup.config.ts` adds the three scope patterns to `external`, so a built desktop bundle never carries its own copy.

## Tiers

No new tiers.

- adhsdk: everything is under `packages/web/packages/site-template/`, which is the `web-site-template` tier (shared; it depends on `web-landing`, `web-themes`, `web-chrome`, `web-features`, `web-next-env` and `web-toolchain`). `frame-vitest.ts` imports only `vite`/`vitest` types.
- temporaltoolkit: everything is under `packages/web/packages/desktop/`, which is the `desktop-package` tier (shared, no dependencies).

Run `abstractr check <new file> --new` for each new source file.

## Recipes

None change:

- adhsdk's `.cookr.json` has 171 roots and none covers `packages/web/packages/site-template`. Its `ignore` list also covers `**/__tests__/**` and `**/*.test.ts`.
- temporaltoolkit's `.cookr.json` roots do not include `packages/web/packages/desktop`; its `desktop` groups are the Apple `TemporalDesktop` sources. Its `ignore` list covers `**/vitest.config.ts`, `**/tsup.config.ts` and `**/*.test.ts`.

Each task still runs `cookr status` to confirm that nothing new is uncovered.

## Versioning

No version is bumped by hand. adhsdk's `.versionr.json` has a `site-template` product (`versionr show`); `proj wt merge` bumps it once at merge. temporaltoolkit has no `.versionr.json`, so its merge bumps nothing.

## Tests

This phase writes the tests and runs none (Phase 9 runs them). Builds and `tsc --noEmit` do run.

**adhsdk, `tools/assemble_site_test.py`** (unittest, through the real assembler against fake sibling repos written into the temp site). It already has `test_transpile_packages_follow_*` at lines 1490-1530 and the `no-such-package` refusal near line 984. New tests:

- `repoPackages` links `adhintegrations/pane` with the right relative path;
- an unknown repo key is refused;
- a missing package under a known repo is refused;
- `transpilePackages` follows a `link:` dependency and a family peer into the sibling manifests, for example pane → `@adh-integrations/hub-api` → `@adh-sdk/data`;
- a sibling repo's `pnpm-workspace.yaml` glob, negation and `..` handling;
- adhfeatures absent and not named gives no problem and no change in output;
- a package name defined in two repos is refused;
- an unmet family peer of a sibling-repo package is refused, with the fix in the message;
- an adhsdk package's `@adh-sdk` peer (for example `persona` → `avatar`) is still not followed, so existing output is unchanged;
- `src/site/linked.ts` content: family-scope `link:` dependencies only, sorted, and including site-template.

**adhsdk, `tools/build-site_test.py`:** two peer workspaces named adhfeatures and adhintegrations are built adhintegrations-first, after the toolkit.

**adhsdk, `src/__tests__/frame-linked-aliases.test.ts`:** it builds a temp app with a fake `node_modules/@adh-sdk/data` (with `exports` for `.`, `./query`, a wildcard key, a nested condition and a `browser` condition) and checks:

- the development and production targets;
- the wildcard expansion;
- the `$` webpack keys;
- the Turbopack `browser` conditional;
- the `./`-relative Turbopack values;
- that a name with no `node_modules` entry is a thrown error naming it.

**adhsdk, `src/__tests__/single-sdk-copy.test.ts`** is the checklist's proof. It builds a temp fixture in which:

- the app's `node_modules/@adh-sdk/data` is copy A;
- `node_modules/@adh-integrations/pane` is a symlink to a package outside the app whose own `node_modules/@adh-sdk/data` is copy B;
- each copy's `index.js` exports `export const copy = 'A'|'B'` and an identity object.

It then makes three checks:

- **Control:** Vite's `createServer` + `ssrLoadModule` on an app entry that imports both directly and through pane, without the fragment. Pane sees B, which proves the fixture really has two copies.
- **With `frameVitestShared(['@adh-sdk/data', '@adh-integrations/pane'])` merged:** both see A, and the identity objects are `===`. A `@adh-sdk/data/query` subpath lands on A too.
- **`frameLinkedAliases`:** maps every `@adh-sdk/data` specifier to a file under A and none under B.

The test uses `vite` directly, so site-template gains `vite` as a devDependency, at the version the workspace override pins (`^8.2.4`).

**temporaltoolkit, `packages/web/packages/desktop/src/single-sdk-copy.test.ts`:** the same two-copy fixture. The control run without desktop's config fragment sees B. The run with it sees one copy of `@adh-sdk/data`. The fragment is exported from a small `vitest.shared.ts` beside the config, so both the config and the test use the same object. desktop gains a `vite` devDependency.

## Proof

- adhsdk, in `packages/web`:
  - `pnpm install`;
  - `pnpm --filter @adh-sdk/site-template exec tsc --noEmit`;
  - `pnpm --filter @adh-sdk/site-template run build` (tsup, types, css, directives).

  Use `tsc --noEmit` rather than `pnpm run lint`, because `lint` also runs the Python tests.
- adhsdk, from site-template: `python3 tools/assemble_site.py --site <adhubwebsite> --check` exits 0 or 1 (differences), never 2 or 3. This shows that today's sites still plan, since they name no `repoPackages`. It is a read-only run.
- temporaltoolkit, in `packages/web`:
  - `pnpm install`;
  - `pnpm --filter @whatsnow-toolkit/desktop run lint`;
  - `pnpm --filter @whatsnow-toolkit/desktop run build`.
- `abstractr check` is clean on every new file, and `cookr status` shows nothing new uncovered.

## Risks

- **Turbopack's server-side aliasing.** adhsdk's `data/src/query/index.tsx:12` says "Turbopack resolveAlias has no server-side path aliasing". The Next docs (16.x) present `resolveAlias` as applying to both server and client, with a `browser` conditional for the client-only case.
  - The aliases here are absolute file targets, not path-prefix rewrites, which is the case the docs show.
  - If Phase 7's site build still loads two copies server-side, the fallback is the `webpack` hook already in place (`next build --webpack`). That switch is the site's.
  - The Phase 7 site builds are the runtime proof for the Next half. This phase proves the alias map and the Vite half.
- **Wildcard expansion size.** `@adh-sdk/ui`'s component wildcard expands to one entry per file. That is dozens of entries, built once per config load.

## Decisions taken as assumptions

- 💡 Phase 4: the alias and dedupe cover all three scopes (`@adh-sdk`, `@adh-integrations`, `@adh-features`), not only `@adh-sdk`, because adhfeatures' own `external/adhintegrations` would otherwise give two copies of pane. A reversal is to shorten `FAMILY_SCOPES` and `FAMILY_SCOPE_PATTERNS` to one entry each.
- 💡 Phase 4: sibling repos are linked through a new `site.json` key `repoPackages` (repo → package directories), with repo roots fixed in a `FAMILY_REPOS` table at `websites/external/<repo>/packages/web`. They are not linked through site `dependencies` written by hand. A reversal is to drop the key and have sites write `link:` dependencies, which the walk already follows.
- 💡 Phase 4: a sibling repo that is not mounted contributes no manifests and no error, so adhfeatures need not exist. Only a package a site names under `repoPackages` is checked for. A reversal is a refusal when a `FAMILY_REPOS` checkout is missing.
- 💡 Phase 4: sibling manifests are found through each repo's own `pnpm-workspace.yaml` `packages:` globs, read by a stdlib line parser. They are not found through fixed globs like adhsdk's `WORKSPACE_MANIFEST_GLOBS`. A reversal is a fixed `("*/package.json",)` per repo.
- 💡 Phase 4: the walk follows `dependencies` with `workspace:` or `link:` specs, plus `peerDependencies` that have a family manifest. Peers are followed only for packages from `FAMILY_REPOS`, so the output for today's adhsdk-only sites is unchanged. A reversal drops the peer branch, which also drops `@adh-sdk/*` reached only through peers from `transpilePackages`.
- 💡 Phase 4: a family peer of a sibling-repo package that the app does not link is a refusal that names what to add. It is not added silently. A reversal turns the problem into an automatic link, which is a one-function change in `plan_package`.
- 💡 Phase 4: the same package name defined by two family repos is a refusal. A reversal is to let the earlier repo in `FAMILY_REPOS` win.
- 💡 Phase 4: `linkedPackages` is a separate generated file, `src/site/linked.ts`, not an export added to `src/site/next.ts`, so a Vitest config imports no Next data. A reversal moves one export.
- 💡 Phase 4: aliases are concrete per-file maps, built from each package's `exports`, with wildcard keys expanded on disk. Webpack keys are `$`-exact and Turbopack values are `./`-relative. Neither bundler's wildcard alias syntax is used. Spec line 253 leaves the syntax to the builder. A reversal is to emit `*` keys for Turbopack only.
- 💡 Phase 4: the alias map is applied in the base Next config, so it holds on Vercel too, not only inside `frameConfig`'s off-Vercel branch. A reversal moves two lines into `frameConfig`.
- 💡 Phase 4: the Next half's runtime proof is the Phase 7 site builds. This phase proves the alias map with a unit test, and the single copy with the Vite fixture. A reversal adds a `next build` fixture test, which needs a full Next install in the test temp dir.
- 💡 Phase 4: the skeleton ships no `vitest.config.ts`. Sites merge `frameVitestShared` from `@adh-sdk/site-template/vitest` into their own config in Phase 7. A reversal ships a skeleton config and moves each site's settings into a `vitest.site.ts` that the skeleton merges.
- 💡 Phase 4: temporaltoolkit desktop declares its own copy of the fragment in `vitest.shared.ts`, and does not import site-template's, so a toolkit package takes no Next site-frame dependency. A reversal is a devDependency on `@adh-sdk/site-template` through desktop's submodule and one import.
- 💡 Phase 4: `build-site.py` builds sibling workspaces in `FAMILY_ORDER` (adhintegrations, then adhfeatures) after the toolkit, not in dependency-name order. A reversal deletes the sort key.
- 💡 Phase 4: site-template and desktop each gain `vite` as a direct devDependency, for the fixture tests' `createServer`. A reversal is to run the fixture through a spawned `vitest` with a config file instead.

## Open questions

None.
