# adh-split Phase 7: Web consumers move

**Parent:** `docs/superpowers/specs/2026-12-03-three-repo-split-design.md`
**Checklist:** `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 7 (lines 97-112)
**Depends on:** Phase 4 (site-template follows the new repos' manifests, one copy of `@adh-sdk/*`), Phase 5 (adhfeatures builds)
**Plan:** `docs/superpowers/plans/2026-12-03-adh-split-phase-7.md`

## Goal

Every web consumer builds against `@adh-integrations/*` and `@adh-features/*`, and no consumer depends on the moved `@adh-sdk` packages. When this phase is done, `tools/find_consumers.py` finds no web consumer of an old name and no mixed repo.

| Repo | Path | What changes |
|---|---|---|
| adh-tools | `tools/closure/payload/workspace-tools/` | `build_shared_deps.py` installs and builds adhsdk, then adhintegrations, then adhfeatures. A new `family_links.py` makes each nested `external/adhsdk` (and adhfeatures' nested `external/adhintegrations`) a symlink to the site repo's own checkout. `fetch_submodules.py` calls it. These changes fan out to every closure repo. |
| adhsdk | `packages/web/packages/adh-registry/src/sites/registry.ts` | Three comments that name `@adh-sdk/adh-site-homes` now name `@adh-features/site-homes`. This is a comment change only. |
| adhbackend | `src/adh/src/vendor/sites-registry.ts` | Re-vendored from adhsdk, so line 967 names `@adh-features/site-homes`. |
| temporaltoolkit | `packages/web/packages/desktop/` | Gains `packages/web/external/adhintegrations`. The desktop imports `@adh-integrations/mail-ui`, and its own copies of the mail browser model and view are deleted. |
| whatsnowwebsite | `websites/whatsnow/` | Gains `websites/external/adhintegrations`. `@adh-sdk/hub-mail` becomes `@adh-integrations/hub-mail`, and the email page imports `@adh-integrations/mail-ui`. |
| adhubwebsite | `site/`, `sites/hub-sdk/`, `websites/agenticdeveloperhub/`, `websites/sdk.agenticdeveloperhub/` | Gains the adhintegrations and adhfeatures submodules. Both `site.json` files move the moved packages to `repoPackages`. Hand-written `site/` sources are repointed, and both apps are re-assembled. |
| adhmarketing | 31 apps under `websites/` | Gains both submodules. Every app is repointed, and the integrations, billing and products apps have their own extra files. |
| adhplaceholders | 9 apps under `websites/` | Gains both submodules, and `site-homes` is repointed. |
| shiprwebsite | `websites/shipr.agenticdeveloperhub/` | Gains both submodules, and `site-homes`, `integrations` and `shipr` are repointed. |
| adregistrywebsite | `websites/agenticdeveloperregistry/` | Gains both submodules, and `site-homes` is repointed. |
| adtoolkitwebsite, adteamwebsite, addocswebsite, adcommunitywebsite, adcookbookwebsite, adresearchwebsite | `site/site.json`, `site/src/home-model.tsx`, `websites/<app>/` | Gain both submodules. `site.json` moves `adh-site-homes` to `repoPackages`, and the apps are re-assembled, which regenerates `transpilePackages`. Community and research merge `frameVitestShared` into `site/app-root/vitest.config.ts`. |

## What exists today

### The name map (Phase 3 and Phase 5)

| Old (adhsdk) | New |
|---|---|
| `@adh-sdk/integrations` | `@adh-integrations/pane` |
| `@adh-sdk/hub-mail` | `@adh-integrations/hub-mail` |
| `@adh-sdk/adh-billing` | `@adh-features/billing` |
| `@adh-sdk/adh-products` | `@adh-features/products` |
| `@adh-sdk/adh-site-homes` | `@adh-features/site-homes` |
| `@adh-sdk/shipr` | `@adh-features/shipr` |

Every subpath the consumers import has a new export:
- `@adh-features/billing` exports `./claim` and `./sources.css`.
- `@adh-features/products` and `@adh-features/shipr` export `./sources.css`.
- `@adh-integrations/pane` exports `./oauth-callback` and `./sources.css`.
- `@adh-features/site-homes` exports every per-site subpath, including `./hub-sdk`, `./shipr`, `./registry` and `./toolkit`.

Evidence: the `exports` keys of each `package.json` under `shared/adhfeatures/packages/web/packages/` and `shared/adhintegrations/packages/web/packages/`.

### What `find_consumers.py` reports today

Evidence: `python3 tools/find_consumers.py --json` from the adhintegrations worktree, saved to `scratchpad/phase-7/fc.json`. It exits 1. `mixed` is `["shared/temporaltoolkit"]`. These are the web hits:

| Repo | Old names (count of hits) | Where |
|---|---|---|
| websites/adhubwebsite | adh-site-homes 110, adh-products 16, integrations 16, adh-billing 12, shipr 2 | `site/app-routes/(hub)/[workspace]/*/[[...path]]/page.tsx:19` (36 routes, plus their assembled copies), `site/app-routes/(hub)/hub.css:43,76,77`, `site/app-routes/(hub)/integrations/oauth-callback/page.tsx:2`, `site/src/components/{workspace/feature-panels.tsx:11,83, workspace/feature-warmers.ts:49,54, workspace/ecosystem-topic-panels.tsx:5, workspace/ecosystemTopicRoute.test.tsx:30,31, settings/topics.ts:5, settings/integrations/IntegrationsPanel.tsx:5, personas/host-seams.tsx:45, …}`, `sites/hub-sdk/src/home-model.tsx:4`, `websites/agenticdeveloperhub/{package.json:22,24, src/site/linked.ts:7,9, src/site/next.ts:168,170,211}`, `websites/sdk.agenticdeveloperhub/src/site/next.ts:70,72,110` |
| websites/adhmarketing | adh-site-homes 62, adh-billing 5, integrations 4, adh-products 2 | `websites/<31 apps>/package.json` and `src/home-model.tsx:5`; `websites/agenticdeveloperbilling/{app/claim/ClaimPurchase.tsx:8, package.json:16, src/site.css:9}`; `websites/agenticdeveloperproducts/{package.json:16,19,32, src/site.css:16,28}`; `websites/agenticdeveloperintegrations/{app/integrations/oauth-callback/page.tsx:2, package.json:21}` |
| websites/adhplaceholders | adh-site-homes 18 | `websites/<9 apps>/package.json` and `src/home-model.tsx:5` |
| websites/shiprwebsite | adh-site-homes 2, integrations 2, shipr 2 | `websites/shipr.agenticdeveloperhub/{package.json:18,20,21, src/home-model.tsx:5, app/integrations/oauth-callback/page.tsx:2, src/site.css:7}` |
| websites/whatsnowwebsite | hub-mail 6 | `websites/whatsnow/{next.config.ts:17, package.json:7,8,20, src/lib/hub-api.ts:7,8}` |
| websites/adregistrywebsite | adh-site-homes 2 | `websites/agenticdeveloperregistry/{package.json:18, src/home-model.tsx:5}` |
| websites/adtoolkitwebsite, adteamwebsite, addocswebsite, adcommunitywebsite | adh-site-homes 4, and one each of billing, products, integrations, shipr | `site/src/home-model.tsx:5`; `websites/<app>/{package.json:20-21, src/home-model.tsx:5, src/site/next.ts:70-110}` |
| websites/adcookbookwebsite | the same 8 | `websites/agenticdevelopercookbook/src/site/next.ts:87-127`, `package.json:23` |
| websites/adresearchwebsite | the same 8 | `site/src/home-model.tsx:8`; `websites/agenticdeveloperresearch/src/site/next.ts:77-118` |
| services/adhbackend | adh-site-homes 1 | `src/adh/src/vendor/sites-registry.ts:967` (the checklist's line 946 has since moved) |
| shared/temporaltoolkit | none old on the web; new names only in `packages/web/packages/desktop/src/single-sdk-copy.test.ts:35-169` | `mixed` comes from its Swift side (`packages/apple/TemporalDesktop/...`). Phase 6's temporaltoolkit branch removes that, and it waits on the Gmail question. |

In the six "regenerate" sites, the `next.ts` hits for billing, products, integrations and shipr are not imports. `assemble_site.py` writes `transpilePackages` from `toolkit_packages()`, which follows `adh-site-homes`' 23 `dependencies`. The new `@adh-features/site-homes` lists them as peers instead.

Evidence: `assemble_site.py:1339` (`toolkit_packages`); and the old `packages/web/packages/adh-site-homes/package.json` against the new `shared/adhfeatures/packages/web/packages/site-homes/package.json`, which has 29 peers.

temporaltoolkit's web desktop imports no old name, but it holds its own copies of the mail browser:
- `packages/web/packages/desktop/src/model/mail-browser-model.ts` and its test.
- `src/apps/mail-browser-view.tsx`.
- Re-exports at `src/index.ts:16,25`.

`@adh-integrations/mail-ui` now holds the same model and view (`shared/adhintegrations/packages/web/packages/mail-ui/src/{mail-browser-model.ts, mail-browser-view.tsx}`). whatsnow's `src/app/email/page.tsx:4` takes the view from the desktop's re-export.

### Consumer apps and the peers they must link

Evidence: `scratchpad/phase-7/peers.py`, which follows required peers the way `assemble_site.py` `peer_problems` (lines 1345-1367) does. Its output is `peers.out`. There are 50 apps across 11 repos:
- adhmarketing 31
- adhplaceholders 9
- adhubwebsite 2
- one each in shiprwebsite, adregistrywebsite and the six sites

Every one of them reaches `@adh-features/site-homes`. Its required peers close over six family packages: `@adh-features/{billing, products, shipr, site-homes}` and `@adh-integrations/{hub-api, pane}`. They also close over 8 to 20 `@adh-sdk/*` packages that the app does not link today. For example, sdk.agenticdeveloperhub misses 19, adhmarketing's apps miss 14 to 20, and agenticdeveloperproducts misses 8.

The hub app (`agenticdeveloperhub`) already links every sdk peer.

### adhsdk pins

Evidence: `scratchpad/phase-7/pins.py`, and `git merge-base --is-ancestor` in `shared/adhsdk`.
- Ten site repos and whatsnowwebsite pin `websites/external/adhsdk` at `f5d4db466`.
- That commit is on adhsdk main, but it lacks `4a9e1c289` (adhintegrations' adhsdk pin) and `ad3655a3e` (adhfeatures' pin), so it lacks Phase 4.
- adhubwebsite pins `e33e04746`, which is adhsdk main's head ("chore(version): data 0.1.12"). That commit contains both pins.

Every consumer moves to adhsdk main at `e33e04746` or later. Two parts of Phase 4 are only in that range: the site-template follows `repoPackages` and the `frameVitestShared` export.

### How the sites build

**Assembled sites** are the six sites, hub and hub-sdk. Their source is `site/site.json` (and `sites/hub-sdk/site.json`). `python3 websites/external/adhsdk/packages/web/packages/site-template/tools/assemble_site.py --site .` writes `websites/<app>`, and `--check` verifies it.

The Vercel `installCommand` is `python3 ../tools/fetch_submodules.py && cd .. && npx --yes pnpm@9.15.9 install --frozen-lockfile --prod=false`. The `buildCommand` is site-template's `tools/build-site.py`. That script installs and builds adhsdk, then each `FAMILY_ORDER` workspace (`build-site.py:62`, `peer_workspaces` at line 111).

Evidence: `adtoolkitwebsite/websites/agenticdevelopertoolkit/vercel.json`.

`repoPackages` maps a family repo (`adhintegrations` or `adhfeatures`) to package directories under `websites/external/<repo>/packages/web/packages` (`assemble_site.py:68-71, 1045-1059`). `peer_problems` refuses any required family-scope peer the app does not link, and names `toolkitPackages` or `repoPackages.<repo>` as the place to add it (`assemble_site.py:1345-1367`).

**Hand-written sites** are adhmarketing, adhplaceholders, shiprwebsite, adregistrywebsite, and hub's admin, help, product-sites and status apps. They `link:../external/adhsdk/packages/web/packages/...` in each app's `package.json`. Their `buildCommand` is the closure's `python3 ../tools/build-site.py`, which calls `build_shared_deps` (`prepare`, then `ensure_toolkit_installed`, then `build_toolkit`). Their `installCommand` is the same `fetch_submodules.py` and pnpm install.

Evidence: `adhmarketing/websites/agenticdeveloperbilling/vercel.json`, and `closure/payload/workspace-tools/build_shared_deps.py:500, 756, 811`.

`build_shared_deps.py` is the same bytes in all 11 closure site repos and in agenticpersonaregistrywebsite (md5 `61b9866818fc40532fc4325972849c12`, from `probe.out`). It lives in adh-tools at `tools/closure/payload/workspace-tools/` and is copied out by `closure fanout`. Today it knows only `external/adhsdk`.

### The nested-adhsdk problem

The new packages `link:` into their own repo's submodules:
- adhintegrations' `hub-api` and `pane` link `../../../../external/adhsdk/...`.
- adhfeatures' packages link `external/adhsdk/...` and `external/adhintegrations/...`.

Inside a site repo those paths resolve under `websites/external/adhintegrations/external/adhsdk` and `websites/external/adhfeatures/external/{adhsdk,adhintegrations}`. A plain submodule init leaves them empty. `fetch_submodules.py:105-115` runs `update --init --recursive`, which fills them with second, unbuilt copies at the family repos' own pins.

Phase 5 solved this inside adhfeatures. `tools/family_web.py` `link_nested` (lines 100-117) makes the nested `external/adhsdk` a symlink to the outer checkout. It refuses a populated checkout and replaces an empty directory.

### Recipes

Evidence: `.cookr.json` of each consumer.
- These `.cookr.json` files depend on adhsdk's cookbook (`eb43aec5-…`, rdid `adhsdk`):
  - adhubwebsite (`websites/external/adhsdk/cookbook`)
  - whatsnowwebsite (also temporaltoolkit's)
  - temporaltoolkit
- None of the other Phase 7 repos has a `.cookr.json`.
- adhbackend's `.cookr.json` has no dependencies.
- The new cookbooks are adhintegrations (`e5c0d856-2aa0-45f3-b171-c548098fbdfb`) and adhfeatures (`d7562605-470c-4d4a-8a33-c082bf44ede3`).

temporaltoolkit's recipe `temporaltoolkit.ingredient.desktop.apps.email.email-app` (entry `91c7eaa1-…`) has implementation rows for `packages/web/packages/desktop/src/model/mail-browser-model.ts` and `src/apps/mail-browser-view.tsx` (`cookbook/index.json:1583,1592`). Both files are deleted. Those two rows go, and the model and view are now adhintegrations' `adhintegrations.ingredient.integrations.mail-ui`.

### The adhbackend comment

`src/adh/src/vendor/sites-registry.ts` is a vendored copy of adhsdk's `packages/web/packages/adh-registry/src/sites/registry.ts`. Its banner says so. `src/adh/tools/vendor-sites-registry.py --check` exits 0 today, which means the copy is byte-identical apart from the banner.

The `@adh-sdk/adh-site-homes` mention is at adhsdk `registry.ts:950` (vendored line 967). The same file names the package at `registry.ts:275` and `:996` (vendored 292 and 1013) in a form `find_consumers.py` does not match. If only adhbackend's copy is edited, `vendor-sites-registry.py --check` fails, and so does `test/sites-registry-vendor.test.ts`.

## Design

### 1. The closure builds the three repos and keeps one adhsdk (adh-tools)

The checklist puts `build_shared_deps.py` in adhubwebsite. It is a closure file, the same bytes in 12 repos, so the change is made once in adh-tools' `tools/closure/payload/workspace-tools/` and fanned out.

- **New `family_links.py`** (in the closure payload, beside `fetch_submodules.py`):
  - `FAMILY = [("adhintegrations", ["adhsdk"]), ("adhfeatures", ["adhsdk", "adhintegrations"])]`, under `websites/external/`.
  - `link_family(websites: Path, build_host: bool) -> list[str]`. For each mounted family repo, it makes `<repo>/external/<dep>` a symlink to `../../<dep>`.
    - The rules follow `link_nested`: an existing correct link stays, an empty directory is replaced, and a wrong link is refused.
    - A populated checkout is refused locally. On a build host (`VERCEL` or `CI` set) it is removed and replaced, because only `fetch_submodules.py` populated it.
  - A family repo that is not mounted is skipped. Its CLI prints one JSON object (`{"ok", "links": [...], "error"?}`) and exits 2 on a refusal.
- **`fetch_submodules.py`**: after the update loop, it calls `family_links.link_family(root/"websites", build_host=True)`.
- **`build_shared_deps.py`**:
  - `prepare()` calls `link_family(build_host=False)` first.
  - After it installs and builds adhsdk, it installs and builds each mounted family workspace in `FAMILY_ORDER` (adhintegrations, then adhfeatures). It uses the same `_ensure_installed` and fingerprint stamp, keyed per workspace, so an unchanged repo is not rebuilt.
  - Each workspace builds with `pnpm -r --filter './packages/*' build`.
- `build-site.py` (closure) needs no change. It calls `build_shared_deps.prepare`.
- Tests are added to `test_build_shared_deps.py` and `test_fetch_submodules.py`, plus a new `test_family_links.py`.

### 2. adhsdk's comment, then adhbackend's copy

- adhsdk `packages/web/packages/adh-registry/src/sites/registry.ts`: lines 275, 950 and 996 say `@adh-features/site-homes` (line 950 is "into `@adh-sdk/adh-site-homes`, so the hub mounts the SAME model…"). This is a comment change, and no code changes.
- adhbackend, after that merges:
  1. Advance `external/adhsdk` to adhsdk main.
  2. Run `python3 src/adh/tools/vendor-sites-registry.py`.
  3. Commit the regenerated `src/adh/src/vendor/sites-registry.ts`.

  `--check` and `test/sites-registry-vendor.test.ts` keep the copy honest.

### 3. temporaltoolkit's desktop takes `@adh-integrations/mail-ui`

- Add the submodule `packages/web/external/adhintegrations` (`ignore = dirty`), beside `packages/web/external/adhsdk`.
- `packages/web/pnpm-workspace.yaml` adds `external/adhintegrations/packages/web/packages/mail-ui` and `.../hub-mail` (mail-ui's peers) as workspace members.
- Add the nested link `packages/web/external/adhintegrations/external/adhsdk -> ../../adhsdk`. This is the same rule as §1. The desktop's `package.json` `prepare` path runs it through a small Python step: `packages/web/tools/link_family.py`, which mirrors `family_links.py`.
- `desktop/package.json`:
  - `peerDependencies` gains `@adh-integrations/mail-ui`.
  - `devDependencies` gains `link:../../external/adhintegrations/packages/web/packages/mail-ui`.
  - Peers are used because `tsup.config.ts` externalises every family package, so the host app supplies the copy.
- `src/apps/email.tsx` and `src/apps/desktop-apps.ts` import `MailBrowserView` and the model from `@adh-integrations/mail-ui`.
- Delete:
  - `src/apps/mail-browser-view.tsx`
  - `src/model/mail-browser-model.ts`
  - `src/model/mail-browser-model.test.ts`
- `src/index.ts:16,25` stops re-exporting them.
- `vitest.shared.ts` already treats `@adh-integrations/*` as a family package (`single-sdk-copy.test.ts:158`), so it needs no change.
- `.abstractr.json:48-52` drops the deleted paths.
- `cookr implements --remove` drops the two rows.
- `.cookr.json` gains the adhintegrations cookbook (`cookr adopt`).
- Tests (written, not run):
  - `src/apps/email.test.tsx` asserts that the email app renders mail-ui's view.
  - `single-sdk-copy.test.ts` gains a case asserting that mail-ui's `@adh-sdk/ui` resolves to the desktop's copy.

### 4. whatsnowwebsite

- Add the submodule `websites/external/adhintegrations` (`ignore = dirty`).
- Advance `websites/external/adhsdk` to adhsdk main, and `websites/external/temporaltoolkit` to temporaltoolkit main once §3 merges.
- `websites/pnpm-workspace.yaml` adds `external/adhintegrations/packages/web/packages/{hub-mail,mail-ui}`.
- `websites/whatsnow/package.json`:
  - `@adh-sdk/hub-mail` becomes `@adh-integrations/hub-mail` (`link:../external/adhintegrations/packages/web/packages/hub-mail`).
  - Add `@adh-integrations/mail-ui`.
  - The `prep` and `prep:dev` scripts (lines 7-8) build those two packages instead of `@adh-sdk/hub-mail`.
- Update:
  - `next.config.ts:17` (`transpilePackages`)
  - `src/lib/hub-api.ts:7-8`
  - `src/app/email/page.tsx:4` (import `MailBrowserView` from `@adh-integrations/mail-ui`)
- `scripts/fetch-submodules.py:77-78` lists the new submodule. It keeps `--recursive`, and runs the same link step afterwards.
- `.cookr.json` gains the adhintegrations cookbook.

### 5. adhubwebsite

- Add the submodules `websites/external/adhintegrations` and `websites/external/adhfeatures`, each with `ignore = dirty`. adhsdk stays at `e33e04746` or advances to main.
- `site/site.json`:
  - `toolkitPackages` drops `adh-site-homes`, `features/adh-billing`, `features/adh-products` and `features/integrations`.
  - Add `"repoPackages": {"adhintegrations": ["hub-api", "pane"], "adhfeatures": ["billing", "products", "shipr", "site-homes"]}`.
  - The assembler's `peer_problems` prints anything still missing, and that is added until `--check` is clean.
- `sites/hub-sdk/site.json`:
  - `toolkitPackages` drops `adh-site-homes`.
  - Add the same `repoPackages` and the 19 sdk peers from `peers.out` to `toolkitPackages`.
- Hand-written `site/` sources move with the closure's `codemod_package_rename.py`, run on `--root site` and `--root sites/hub-sdk`. It rewrites imports, CSS `@import` and Tailwind `@source`, covering:
  - the 36 `page.tsx:19`
  - `hub.css:43,76,77`
  - `oauth-callback/page.tsx:2`
  - the components
  - the two test files (`ecosystemTopicRoute.test.tsx:30,31`, `hubDataScope.test.tsx:16`)
  - `sites/hub-sdk/src/home-model.tsx:4`
- Re-assemble both apps. That regenerates:
  - `websites/agenticdeveloperhub/{package.json, src/site/next.ts, src/site/linked.ts}` and the copied routes
  - `websites/sdk.agenticdeveloperhub/...`
- Merge `frameVitestShared(linkedPackages)` into `site/app-root/vitest.config.ts` with Vite's `mergeConfig`. The app's own aliases (react, next, use-sync-external-store) stay and take precedence. `REACT_DEDUP_DEPS` gains `/^@adh-integrations\//` and `/^@adh-features\//`.
- `.cookr.json` gains both new cookbooks (`cookr adopt --dependency websites/external/adhintegrations/cookbook` and `.../adhfeatures/cookbook`).

### 6. adhmarketing

- Add both submodules (`ignore = dirty`), and advance adhsdk to main.
- Run `codemod_package_rename.py` over `websites/` with four moves:
  - `@adh-sdk/adh-site-homes=@adh-features/site-homes:link:../external/adhfeatures/packages/web/packages/site-homes`
  - `@adh-sdk/adh-billing=@adh-features/billing:link:../external/adhfeatures/packages/web/packages/billing`
  - `@adh-sdk/adh-products=@adh-features/products:link:../external/adhfeatures/packages/web/packages/products`
  - `@adh-sdk/integrations=@adh-integrations/pane:link:../external/adhintegrations/packages/web/packages/pane`

  That covers:
  - the 31 `package.json` and `src/home-model.tsx:5`
  - `agenticdeveloperbilling/{app/claim/ClaimPurchase.tsx:8, src/site.css:9}`
  - `agenticdeveloperproducts/src/site.css:16,28`
  - `agenticdeveloperintegrations/app/integrations/oauth-callback/page.tsx:2`
- Each app's `package.json` gains `link:` entries for the peers it is missing: the other family packages and the sdk peers in `peers.out`. The closure's `add_toolkit_dep.py` writes them.
- `pnpm-lock.yaml` is refreshed.

### 7. adhplaceholders, shiprwebsite, adregistrywebsite

These follow §6.
- adhplaceholders: 9 apps, site-homes only.
- shiprwebsite:
  - site-homes, plus `@adh-sdk/integrations=@adh-integrations/pane` and `@adh-sdk/shipr=@adh-features/shipr`.
  - Covers `package.json:18,20,21`, `src/home-model.tsx:5`, `app/integrations/oauth-callback/page.tsx:2` and `src/site.css:7`.
- adregistrywebsite: site-homes only (`package.json:18`, `src/home-model.tsx:5`).

Each repo gains both submodules, advances adhsdk to main, adds missing peers, and refreshes `pnpm-lock.yaml`.

### 8. The six assembled sites

For adtoolkitwebsite, adteamwebsite, addocswebsite, adcommunitywebsite, adcookbookwebsite and adresearchwebsite:
- Add both submodules (`ignore = dirty`), and advance adhsdk to main.
- `site/site.json`:
  - `toolkitPackages` drops `adh-site-homes` and gains the sdk peers `peer_problems` names.
  - Add `"repoPackages": {"adhintegrations": ["hub-api", "pane"], "adhfeatures": ["billing", "products", "shipr", "site-homes"]}`.
- `site/src/home-model.tsx:5` (research `:8`) imports `@adh-features/site-homes/<site>`.
- Re-assemble. This regenerates `websites/<app>/{package.json, src/home-model.tsx, src/site/next.ts, src/site/linked.ts}`. The new `transpilePackages` lists the new names, because `toolkit_packages()` follows the family manifests.
- community and research have `site/app-root/vitest.config.ts`, so they merge `frameVitestShared(linkedPackages)` (as in §5) and add the two scopes to `REACT_DEDUP_DEPS`. The other four have no vitest config (`probe.out`), so there is nothing to merge.

## Tiers

- adh-tools' closure is a tooling tier. `family_links.py` is new there, beside `fetch_submodules.py`, and imports nothing above it.
- In each site repo the change is to consumers, which are the top tier. Nothing moves down.
- temporaltoolkit's `.abstractr.json` drops the deleted mail paths. `abstractr check` runs on every changed file.

## Recipes

- temporaltoolkit:
  - `cookr implements --remove packages/web/packages/desktop/src/model/mail-browser-model.ts temporaltoolkit.ingredient.desktop.apps.email.email-app`, and the same for `.../apps/mail-browser-view.tsx`.
  - `cookr adopt -p . --rdid temporaltoolkit --dependency packages/web/external/adhintegrations/cookbook`.
- whatsnowwebsite: `cookr adopt -p . --rdid <its rdid> --dependency websites/external/adhintegrations/cookbook`.
- adhubwebsite: `cookr adopt` with both `websites/external/adhintegrations/cookbook` and `websites/external/adhfeatures/cookbook`.
- Every repo with a `.cookr.json` runs `cookr status` before its last commit.

## Versioning

- No version is bumped by hand. `proj wt merge` runs `versionr bump --branch --commit` in each repo that has `.versionr.json`.
- adh-tools has one (the closure is a product).
- Repos without versionr are not given one.

## Tests (written in this phase, run in Phase 9)

- adh-tools:
  - `test_family_links.py` covers: creates the link; existing link left alone; wrong link refused; empty directory replaced; populated checkout refused locally and replaced on a build host; repo not mounted skipped.
  - `test_build_shared_deps.py` covers: the family workspaces build after adhsdk, in order; an unmounted family repo is skipped; per-workspace stamps.
  - `test_fetch_submodules.py` covers: `link_family` runs after the update.
- temporaltoolkit: `email.test.tsx`, and the new `single-sdk-copy.test.ts` case.
- whatsnowwebsite: a test that `src/app/email/page.tsx` renders `MailBrowserView` from mail-ui (`src/app/email/page.test.tsx`).
- adhubwebsite: the two existing tests are repointed. `site/app-root/vitest.config.test.ts` asserts that the merged config inlines `@adh-features/*`.
- community and research: a `vitest.config.test.ts` with the same assertion.
- adhbackend: none new. `test/sites-registry-vendor.test.ts` already covers the copy.

## Proof

1. `python3 tools/find_consumers.py --json` (adhintegrations) after every consumer's branch merges:
   - No consumer has a non-empty `old.web`.
   - `mixed` is empty.
   - The exit code is 0, with no Swift consumers left after Phase 6's merges.
2. In each site repo, `assemble_site.py --site . --check` exits 0 (assembled sites), `python3 websites/tools/build_shared_deps.py` exits 0, and `next build` succeeds for every changed app.
3. `realpath websites/external/adhfeatures/external/adhsdk` equals `realpath websites/external/adhsdk` in every site repo.

## Merge order

1. adh-tools (closure). Then `closure fanout --apply` inside each site repo's branch.
2. adhsdk (comment).
3. temporaltoolkit (web desktop).
4. whatsnowwebsite, after temporaltoolkit, because it advances that pointer.
5. adhubwebsite, adhmarketing, adhplaceholders, shiprwebsite, adregistrywebsite, and the six sites, in any order.
6. adhbackend, after adhsdk.
7. find_consumers proof over main.

adhintegrations and adhfeatures need no branch. Their mains already hold every package. The adhintegrations Phase 6 branch need not merge first, because Phase 7 uses only web packages on main.

## Risks

- **Turbopack and symlinked `link:` targets.** The nested symlink makes two paths to one directory, and Turbopack may treat them as two modules. The fallback is `next build --webpack` for the app that fails. The one-copy alias from Phase 4 is the guard. Proof step 3 checks the links.
- **The adhsdk jump.** Ten repos move about 291 adhsdk commits (`f5d4db466` to `e33e04746`). Breakage unrelated to the split may show. It is fixed in the consumer, and if it is adhsdk's, it is reported.
- **Peer sprawl.** site-homes' 29 required peers make every placeholder link about 20 sdk packages. The build compiles the same packages it already compiled as adh-site-homes' dependencies, so the build time barely moves.
- **Vercel cannot fetch the private repos.** See ❓ below.

## Decisions taken as assumptions

- 💡 Phase 7: every consumer app links every required peer of the family packages it reaches (6 family packages and up to 20 `@adh-sdk/*`), which is what `assemble_site.py` `peer_problems` demands of assembled sites; hand-written sites follow the same rule so the Phase 4 one-copy alias holds. A reversal marks site-homes' unused peers optional in adhfeatures, which is an adhfeatures change.
- 💡 Phase 7: one copy of adhsdk per site repo is made by symlinks (`external/adhintegrations/external/adhsdk`, `external/adhfeatures/external/{adhsdk,adhintegrations}` → the outer checkouts), by a new closure `family_links.py` modelled on adhfeatures' `link_nested`; on a build host it replaces a populated nested checkout, locally it refuses. A reversal stops `fetch_submodules.py` recursing into family repos and fetches the nested submodules empty.
- 💡 Phase 7: the `build_shared_deps.py` change is made in adh-tools' closure payload and fanned out with `closure fanout --apply` to all 12 closure repos (agenticpersonaregistrywebsite included), not hand-edited in adhubwebsite, because the file is byte-identical in all of them. A reversal edits adhubwebsite's copy only, and `closure check` then reports drift.
- 💡 Phase 7: family workspaces build with a per-workspace fingerprint stamp, reusing `_ensure_installed`/`_tree_fingerprint`, so an unchanged repo is skipped. A reversal always rebuilds them.
- 💡 Phase 7: the desktop drops its mail re-exports instead of re-exporting mail-ui's, and whatsnow's email page imports `@adh-integrations/mail-ui` directly. A reversal adds two `export … from '@adh-integrations/mail-ui'` lines to `desktop/src/index.ts`.
- 💡 Phase 7: `@adh-integrations/mail-ui` is a peer (plus a dev `link:`) of the desktop, because tsup externalises family packages and the host must own the copy. A reversal makes it a dependency and bundles it.
- 💡 Phase 7: temporaltoolkit gains `packages/web/external/adhintegrations` as a submodule for the web, separate from Phase 6's climbing path for Apple. A reversal climbs to a consumer's checkout, which breaks temporaltoolkit's standalone web build.
- 💡 Phase 7: the adhbackend comment is fixed at its source (adhsdk `registry.ts:275,950,996`) and re-vendored, rather than edited in the vendored copy, since `vendor-sites-registry.py --check` refuses a hand edit. A reversal leaves the comment to Phase 8 and accepts one `find_consumers.py` hit.
- 💡 Phase 7: hand-written sites are repointed with the closure's `codemod_package_rename.py` (imports, `package.json`, CSS `@import`, Tailwind `@source`) and missing peers added with `add_toolkit_dep.py`, rather than new scripts. A reversal is a hand edit per file.
- 💡 Phase 7: whatsnow keeps its own `scripts/fetch-submodules.py` with `--recursive` and runs the link step after it. A reversal moves whatsnow onto the closure.
- 💡 Phase 7: hand-written sites' vitest configs are not changed, since none of their tests import a moved package and the checklist item names `app-root/vitest.config.ts`; only hub, community and research have one. A reversal adds the two scopes to each hand-written config's dedup list.
- 💡 Phase 7: `frameVitestShared` is merged with `mergeConfig`, the site's own aliases kept and listed first. A reversal replaces the site config with the frame's.
- 💡 Phase 7: every new `.gitmodules` entry has `ignore = dirty`, so the nested symlinks do not show as changes. A reversal drops the line and accepts a dirty status.
- 💡 Phase 7: every consumer advances adhsdk to main (`e33e04746` or later), since `f5d4db466` lacks Phase 4's `repoPackages` and `frameVitestShared`. A reversal pins `ad3655a3e`, the oldest commit holding both family pins.
- 💡 Phase 7: site-template's own `build-site.py` is not changed; the closure's `fetch_submodules.py` (the `installCommand` of both site shapes) makes the links before it runs. A reversal adds a link guard to site-template.

## Open questions

- ❓ Phase 7: adhintegrations and adhfeatures are PRIVATE on GitHub (`gh repo view … --json visibility`), adhsdk is PUBLIC. Vercel fetches only public submodules; the closure's `fetch_submodules.py` uses `GH_SUBMODULE_TOKEN`. Does that token (on every Vercel project of the 11 site repos) get read access to both repos, or do the repos go public? **Blocks:** every repointed site's Vercel build, and so the merge of tasks 5-15 to a branch Vercel deploys.
- ❓ Phase 7: `find_consumers.py` reports `shared/temporaltoolkit` as mixed until Phase 6's temporaltoolkit branch merges, and that merge waits on the Gmail question (checklist, Phase 6). **Blocks:** the checklist item "`find_consumers.py` reports no web consumer of the old names and no mixed repo"; the web half can be proven, the "no mixed repo" half cannot.
