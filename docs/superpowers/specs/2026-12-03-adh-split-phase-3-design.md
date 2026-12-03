# adh-split Phase 3: the web integrations move into adhintegrations

Parent spec: `docs/superpowers/specs/2026-12-03-three-repo-split-design.md`, in the web table at lines 108-127 and the section "Web: a single copy of each `@adh-sdk` package" at lines 173-180.
Checklist: `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 3, lines 40-53.

## Goal

Four packages build in adhintegrations' own pnpm workspace (`packages/web/`): `@adh-integrations/hub-api`, `pane`, `hub-mail` and `mail-ui`. Their `@adh-sdk/*` imports are peer dependencies. In the workspace they are satisfied through `link:` into `external/adhsdk`.

The code is copied from adhsdk and temporaltoolkit, then renamed. This phase only reads adhsdk and temporaltoolkit. Their tracked files are not changed. The one exception is ignored build output: `node_modules/` and `dist/` inside `external/adhsdk/packages/web`, which adhsdk's `.gitignore` ignores at lines 9-11. See "How `@adh-sdk` resolves".

Each package keeps its public exports (spec line 127). A consumer moving over in Phase 6 changes only the import specifier.

## What Phase 1 already landed

Phase 1 landed the workspace scaffold, and Phase 3 builds on it without creating it again:

- pnpm `9.15.9`, set in `packages/web/package.json`;
- `pnpm-workspace.yaml`, set to `./packages/*`;
- `tsconfig.base.json`, `vitest.setup.ts`, and the presets `packages/web/packages/{tsup,vitest}.preset.ts` (`integrationTsup`, `integrationVitest`);
- `@adh-integrations/core`.

So the checklist item "`packages/web` workspace set up with adhsdk's toolchain" is marked done in this phase without new work, as the master checklist's 💡 at line 147 foresaw.

The new packages sit beside core at `packages/web/packages/<name>/`. Because the workspace glob is `./packages/*`, it picks them up without an edit.

## Where each package comes from

Source paths are under the adhsdk submodule at `80010f541`, except mail-ui.

| New package | Folder here | From | Files copied |
|---|---|---|---|
| `@adh-integrations/hub-api` | `packages/web/packages/hub-api/` | `@adh-sdk/data` 0.1.7, `packages/web/packages/data/src/integrations/` (the `./integrations` subpath, data `package.json:85-88`, tsup entry `tsup.config.ts:21`) | `integrations.ts` (767 lines), `wire.ts` (501), `index.ts` (1), `__tests__/integrations.test.ts` (377). Plus two files from outside that folder: `src/__tests__/oauth-state.test.ts` (146), which tests `../integrations/integrations`, and `src/__tests__/v1-fetch.ts` (32), the fetch-mock helper the integrations test imports |
| `@adh-integrations/pane` | `packages/web/packages/pane/` | `@adh-sdk/integrations` 0.1.1, `packages/web/packages/features/integrations/` | the whole package: 45 files, which are 20 source files and 19 test files under `src/`, plus `package.json`, `sources.css`, `tsconfig.json`, `tsconfig.build.json`, `tsup.config.ts` and `vitest.config.ts` |
| `@adh-integrations/hub-mail` | `packages/web/packages/hub-mail/` | `@adh-sdk/hub-mail` 0.1.0, `packages/web/packages/hub-mail/` | 10 files: `src/{hub-mail-client.ts 130, hub-mail-client.test.ts 228, index.ts 12, snapshot.ts 86, types.ts 85}`, `package.json`, `tsconfig.json`, `tsconfig.build.json`, `tsup.config.ts` and `vitest.config.ts` |
| `@adh-integrations/mail-ui` | `packages/web/packages/mail-ui/` | temporaltoolkit `packages/web/packages/desktop/` at `main` `8b63531` | `src/model/mail-browser-model.ts` (155), `src/model/mail-browser-model.test.ts` (98 lines, 6 tests) and `src/apps/mail-browser-view.tsx` (112) |

How the counts were taken:

- Pane: `find src -name '*.test.*' | wc -l` gives 19, and the non-test `.ts`/`.tsx` files give 20. A `find` over the package without `node_modules`/`dist` gives 45.
- `data/src/integrations`: `find` gives 4.
- hub-mail: `find` gives 10.
- The temporaltoolkit line counts come from `wc -l`.

The pane's 20 source files are:

- `AddIntegrationModal`, `AudienceSyncSettings`, `ConnectAccountDialog`, `ConnectionDataView`;
- `destinations`, `first-read`, `index`, `integration-draft-store`, `integrationBulkActions`, `integrationPortability`;
- `IntegrationData`, `IntegrationDetail`, `IntegrationDetailView`, `IntegrationsFeature`, `IntegrationsOAuthCallback`, `IntegrationsPane`;
- `oauth-callback-store`, `parse-path`, `PlaidLinkLauncher`, `ProviderConnections`.

Of its 19 tests, four are under `src/__tests__/` (`IntegrationsPane.{bar,filter,gear,selection}.test.tsx`), and the other 15 sit beside their sources.

## Renames

### hub-api

The data-relative imports in `integrations.ts:21-30` become imports through the peer packages. They name the same functions, which `@adh-sdk/data` already exports from its root (`data/src/index.ts:13-24, 38`).

| In data | In hub-api |
|---|---|
| `authedJson`, `authedRequest`, `isNotFound` from `../http` | from `@adh-sdk/data` |
| `enc` from `../client-helpers` | from `@adh-sdk/data` |
| `decodeBase64UrlJson`, `listAllV1`, `unixToIso`, `withV1Query` from `../http` | from `@adh-sdk/auth/client` (`auth/src/client.ts:13-28`; `auth/package.json:22` exports `./client`) |

data's `http.ts` re-exports the last four from `@adh-sdk/auth/client`. Importing them from there directly means hub-api does not depend on data re-exporting them.

In the tests:

- the integrations test's `../../__tests__/v1-fetch` becomes `./v1-fetch`;
- the oauth-state test's `../integrations/integrations` becomes `../integrations`.

Both tests land in `src/__tests__/`.

### pane

| adhsdk | adhintegrations | Where, from `grep` over `src/` |
|---|---|---|
| `@adh-sdk/data/integrations` | `@adh-integrations/hub-api` | 37 lines: imports in 22 files; 14 `vi.mock(...)`; one `importOriginal<typeof import(...)>` at `IntegrationsOAuthCallback.test.tsx:51`; one comment at `destinations.ts:35` |
| `@adh-sdk/integrations` (package name and comments) | `@adh-integrations/pane` | `package.json:2`, `index.ts:1`, `parse-path.ts:16`, `sources.css:1,8` |

Everything else stays an `@adh-sdk/*` import. That covers `@adh-sdk/data`'s non-integration symbols (`useResourceList`, `errMsg`, `workspacesApi` and others, 14 imports), `data/ecosystems`, `data/personas`, `data/query`, `auth`, `crud`, `resource`, and the `ui/...` subpaths.

### hub-mail

The only rename is the package name: `@adh-sdk/hub-mail` becomes `@adh-integrations/hub-mail`. Its source imports only relative paths and vitest. No package in adhsdk imports it: a grep finds only its own `package.json`.

### mail-ui

The folders flatten to `src/mail-browser-model.ts`, `src/mail-browser-model.test.ts` and `src/mail-browser-view.tsx`. The view's `../model/mail-browser-model` import becomes `./mail-browser-model`.

The types keep their `Desktop*` names: `DesktopMailAccount`, `DesktopMailMessageSummary`, `DesktopMailMessage` and `DesktopMailClient`. Phase 7's change in temporaltoolkit is then only the specifier.

The view keeps its three CSS variables, `--desktop-separator`, `--desktop-error` and `--desktop-selection` (`mail-browser-view.tsx:32,51,53,110`). The doc comments that name "adhsdk's `HubMailClient`" and "recipe: email-app" are reworded to `@adh-integrations/hub-mail` and the `mail-ui` recipe.

## Package layout and exports

Every package copies core's shape:

- `type: module`, `license: Apache-2.0`, `files: ["dist"]`;
- `exports` with the conditions `types` → `dist/*.d.ts`, `development` → `src`, `import` → `dist/*.js`;
- the scripts `build` (`tsup && pnpm run build:types`), `build:types`, `dev`, `clean` (core's `node -e` rmSync one-liner, never `rm -rf`), `lint` (`tsc --noEmit`) and `test` (`vitest run`);
- `tsconfig.json` extends `../../tsconfig.base.json`, and `tsconfig.build.json` is core's, excluding tests.

Every package starts at version `0.1.0`. A version bump happens only at merge.

| Package | `exports` | tsup entries |
|---|---|---|
| hub-api | `.` | `integrationTsup(['src/index.ts'])` |
| pane | `.`; `./sources.css` → `./sources.css`; `./oauth-callback` → `IntegrationsOAuthCallback`; `./parse` → `parse-path`, each with the same three conditions as in adhsdk | `integrationTsup(['src/index.ts', 'src/parse-path.ts', 'src/IntegrationsOAuthCallback.tsx'])` |
| hub-mail | `.` | `integrationTsup(['src/index.ts'])` |
| mail-ui | `.` | `integrationTsup(['src/index.ts'])` |

Notes on the table:

- Pane keeps `files: ["dist", "sources.css"]` and `sideEffects: ["**/*.css"]`.
- hub-mail keeps `sideEffects: false`.
- mail-ui gets a new `src/index.ts` that re-exports the model's eight exports and `MailBrowserView`.
- The preset already keeps `/^@adh-sdk\//`, `/^@adh-integrations\//`, `react`, `next/` and `lucide-react` external (`tsup.preset.ts`). So no `@adh-sdk` code is bundled into these packages.

## Dependencies

| Package | `peerDependencies` | `dependencies` | `devDependencies` (beyond core's toolchain: tsup, typescript, vitest, jsdom, `@types/node`, `esbuild-plugin-preserve-directives`) |
|---|---|---|---|
| hub-api | `@adh-sdk/auth ^0.1.1`, `@adh-sdk/data ^0.1.7` | none | `@adh-sdk/auth` and `@adh-sdk/data` as `link:../../../../external/adhsdk/packages/web/packages/{auth,data}` |
| pane | `@adh-sdk/auth ^0.1.1`, `crud ^0.1.0`, `data ^0.1.7`, `resource ^0.1.0`, `ui ^0.1.3`; `@adh-integrations/hub-api ^0.1.0`; `next >=15`, `react ^19`, `react-dom ^19` (as in adhsdk) | `class-variance-authority ^0.7.1`, `lucide-react ^1.16.0`, `react-plaid-link 4.1.1` (as in adhsdk) | the five `@adh-sdk/*` as `link:`; `@adh-integrations/hub-api` as `workspace:*`; adhsdk's dev list unchanged (`@base-ui/react`, `@dnd-kit/*`, testing-library, `@types/react 19.2.18`, `@types/react-dom`, `clsx`, `harper.js`, `next ^15.1.0`, `react`/`react-dom ^19.2.7`, `tailwind-merge`) |
| hub-mail | none (it imports no package) | none | tsup, typescript, vitest only |
| mail-ui | `react ^19`, `react-dom ^19` | none | `react`, `react-dom`, `@types/react`, `@types/react-dom`, `@testing-library/react`, `@testing-library/jest-dom`; `@adh-integrations/hub-mail` as `workspace:*`, for the fit test only |

The peer version ranges are the installed version with a caret. On `0.x`, a caret means "below the next minor", which is the range adhsdk keeps compatible.

`pane` lists hub-api as a peer, not a dependency. A consumer then owns the one copy, as it does for `@adh-sdk/*` (spec line 175).

### How `@adh-sdk` resolves

A `link:` dependency is a symlink. pnpm does not install the linked package's own dependencies.

`@adh-sdk/data` declares `@adh-sdk/adh-ui`, `auth` and `ui` as `workspace:*`, plus the tanstack packages (`data/package.json:175-183`). Those resolve only inside adhsdk's own installed workspace. That workspace is not installed today: `external/adhsdk/packages/web/node_modules` and the packages' `dist/` do not exist.

`tsc` reads each `@adh-sdk` package's `types` entry, `./dist/*.d.ts`, so type-checking also needs adhsdk's packages built.

A new script, **`tools/adhsdk_web.py`**, does both:

- `pnpm install --frozen-lockfile` in `external/adhsdk/packages/web`;
- `pnpm --filter '@adh-sdk/<pkg>...' run build` for `auth`, `crud`, `data`, `resource` and `ui`. The trailing `...` includes each package's own dependencies.

It writes only ignored paths inside the submodule (adhsdk `.gitignore:9-11`), so `git -C external/adhsdk status` stays clean. It prints JSON with each command and its exit code. `tools/adhsdk_web_test.py` sits beside it.

The script is the repo's Python wrapper, like `xcgen.py`. It reads the pnpm version from `external/adhsdk/packages/web/package.json`'s `packageManager`.

### One React in the tests

Vitest resolves a `link:`ed package by its real path, `external/adhsdk/...`. From there it would load `react` out of adhsdk's `node_modules`, a second copy beside the workspace's own, and hooks would break.

`integrationVitest` gains a `dedupe` option, `resolve.dedupe`, which defaults to `['react', 'react-dom']`. This is the Vitest half of the treatment the spec gives React (line 176), applied inside this repo's own workspace.

## Vitest setup per package

| Package | `vitest.config.ts` |
|---|---|
| hub-api | `integrationVitest()` |
| pane | `integrationVitest({ setupFiles: ['./src/test/vitest-setup.ts'] })` |
| hub-mail | its own `defineConfig`, with node environment and `include: ['src/**/*.test.ts']`, copied verbatim |
| mail-ui | `integrationVitest()` |

**Pane.** adhsdk's pane reached `../../data/vitest-setup.ts`, a path inside adhsdk's workspace. Here the pane gets its own setup file, `src/test/vitest-setup.ts`, with the same two lines: `afterEach(() => getToolkitQueryClient().clear())`. It imports from `@adh-sdk/data/query` (`data/package.json:20-23`, `data/src/query/index.tsx:170`).

**hub-mail.** The preset forces jsdom and the shared DOM shims. hub-mail's test needs neither, so its config is kept rather than forced onto the preset.

## Tiers (`.abstractr.json`)

There are four new shared tiers. `imported_as` comes free from each folder's `package.json`.

| Tier | `paths` | `depends_on` | `holds` |
|---|---|---|---|
| `web-integrations-hub-api` | `packages/web/packages/hub-api/` | `web-toolchain` | `integrationsApi`, the provider/connection wire types and the OAuth-state helpers: the client for the hub's `/api/integrations` |
| `web-integrations-pane` | `packages/web/packages/pane/` | `web-integrations-hub-api`, `web-toolchain` | the Integrations feature: pane, detail, add/connect dialogs, OAuth callback, destinations, portability, `sources.css` |
| `web-integrations-hub-mail` | `packages/web/packages/hub-mail/` | `web-toolchain` | `createHubMailClient`: hub-synced Gmail read in the browser |
| `web-integrations-mail-ui` | `packages/web/packages/mail-ui/` | `web-toolchain` | `MailBrowserModel` and `MailBrowserView`: the mail browser over any `DesktopMailClient` |

Notes:

- `repo-tools`' `holds` gains `adhsdk_web.py`.
- mail-ui does not depend on hub-mail. Only its fit test imports hub-mail, and tests are never checked.
- The `@adh-sdk/*` imports map to no tier. `vendored-adhsdk` is `external/`, which has no `package.json`, so it cannot be a target of `upward_dependency`. Each task runs `abstractr check <file> --new` on one file per package to confirm this.

## Recipes

- **`adh/hub/integrations`** (UUID `45c318d7-dd3e-491c-8811-eb2a3d79bca9`, ingredient 1.1.1, status review) moves with hub-api, as the spec says (line 188).
  - It is copied as Phase 2 copied the 31: prefix the adhsdk links in a scratch copy of `adh/hub/integrations.md`, then `cookr convert --out cookbook/integrations/hub-api`, `cookr compile --target doc` and `cookr update`.
  - Its `related` UUIDs `39a7192e-7e1e-4e93-b615-312a5ddf69b0` (`adh/hub/access`) and `87ca0139-6cd0-46dd-a9fb-40ad3406f175` (`ecosystem-config`) stay in adhsdk. They become `eb43aec5-c57d-48c2-acc5-f3ebae99aec1/<uuid>`.
  - Its seven `cookbook:00bf1936-…/…` links into agenticcookbook are already qualified and stay as they are.
  - Its `references` list names adhsdk paths ending "(adhsdk)". The three `data/src/integrations/*` entries become `packages/web/packages/hub-api/src/*`. `http.ts`, `client-helpers.ts`, `auth/src/client.ts` and `tokens.ts` stay as adhsdk references.
  - The web implementation is claimed at `packages/web/packages/hub-api/src/`, patch-bumped and confirmed.
  - `versions/1.1.0/` is not copied, because `convert` reads the doc. The Change History part carries the history.
- **`hub-mail-web-client`** (`6b0f3c52-8e47-4d1a-9a35-2f7c1d9e4a60`) already holds a `planned` web claim at `packages/web/packages/hub-mail/src/` (Phase 2; master checklist line 155). Once the package is copied, the code is read against version 1.2.1 and the claim is confirmed with `cookr confirm --platform web`.
- **New `mail-ui` recipe** (ingredient, web):
  - `.cookr.json` gains the root `packages/web/packages/mail-ui/src:web:ui:integrations/mail-ui`, written by `cookr adopt --rdid adhintegrations --root …`, which merges pure additions (cookr `modules/adopt.py:86-105`).
  - Then `cookr prompt extract mail-ui --out-dir <scratch>`, a writer subagent on the brief, the verify pass, then `cookr update`, `cookr implements … packages/web/packages/mail-ui/src/ --platform web` and `cookr confirm`.
  - It relates to `integrations/mail/mail-browser-model`, the Swift model it mirrors in part, and to `hub-mail-web-client`, the client that fits it.
- **No new roots** for hub-api or hub-mail: directory claims cover them, as in Phase 2. **The pane gets a new recipe**: no adhsdk recipe claims `features/integrations`, and adhsdk's `.cookr.json` has no root for it, so it is written here the way `mail-ui`'s is — `cookr adopt` adds the root `packages/web/packages/pane/src:web:ui:integrations/pane`, then extract, writer, verify, implements, confirm (💡, was ❓ 2).

## Versioning (`.versionr.json`)

`versionr --json init --dry-run --force`, run 2026-12-03, prints the web products with each one named after its folder. adhsdk does the same, for example `data` → `packages/web/packages/data`.

Phase 3 adds five entries, all `format: package_json`:

- `core`, at `packages/web/packages/core`, which Phase 1 left out;
- `hub-api`, `pane`, `hub-mail` and `mail-ui`.

Each entry's `file` is the package's `package.json`, written exactly as `--dry-run` prints them once the folders exist.

The workspace root that `--dry-run` also prints (`adhintegrations`, at `packages/web`) is not added. Its name collides with the repo product `adhintegrations` at `.`, and it is a private manifest, not a product.

`versionr check` and `versionr show` confirm the entries. No version is bumped.

## Tests

The tests that move run unchanged except for specifiers:

- **hub-api:** `src/__tests__/integrations.test.ts`, `src/__tests__/oauth-state.test.ts` and the `v1-fetch.ts` helper.
- **pane:** all 19 test files.
- **hub-mail:** `src/hub-mail-client.test.ts`.
- **mail-ui:** `src/mail-browser-model.test.ts` (6 tests).

The new tests:

- **`mail-ui/src/mail-browser-view.test.tsx`** renders `MailBrowserView` over a fake `DesktopMailClient` and checks:
  - the empty-accounts sentence;
  - that account buttons and `aria-current` follow selection;
  - that choosing a message shows its subject, `From:`, `To:` and body;
  - that an error shows in `role="alert"`;
  - "Select a message to read it." before any choice.

  Each assertion reads text or roles from `mail-browser-view.tsx:33-93`.
- **`mail-ui/src/__tests__/hub-mail-fit.test.ts`** checks that `HubMailClient` from `@adh-integrations/hub-mail` is assignable to `DesktopMailClient`. It does this with `expectTypeOf`, type-checked by `tsc --noEmit`. It backs the claim at `mail-browser-model.ts:25`, which until now only a comment made.
- **`pane/src/__tests__/exports.test.ts`** imports `../parse-path` and `../IntegrationsOAuthCallback` and checks that `package.json`'s `exports` maps `./parse`, `./oauth-callback` and `./sources.css` to files that exist. This is the subpath contract the spec keeps (line 114).
- **`tools/adhsdk_web_test.py`** checks the commands the script builds and that it reports a missing submodule, with `subprocess` mocked.

This phase writes the tests and runs none. Builds and `tsc` run, as Phase 2 compiled.

## Proof

- `python3 tools/adhsdk_web.py` exits 0.
- `cd packages/web && pnpm install`.
- `pnpm --filter @adh-integrations/<pkg> run lint` and `run build` for each of the four packages. `pnpm -r build` exits 0.
- `git -C external/adhsdk status --porcelain` is empty.
- `abstractr map` lists the four tiers.
- `versionr check`.
- `cookr validate`.

## Decisions taken as assumptions

- 💡 Phase 3: the workspace scaffold is Phase 1's. The checklist item is marked done on the evidence of `packages/web/{package.json,pnpm-workspace.yaml,tsconfig.base.json,vitest.setup.ts}` and the two presets. A reversal would move the presets, which are two files.
- 💡 Phase 3: `tools/adhsdk_web.py` installs and builds adhsdk's web workspace inside the submodule, writing only ignored `node_modules/` and `dist/`. Consumers do the same through `build_shared_deps.py` (spec line 182). A reversal is to list `../../external/adhsdk/packages/web/packages/*` in `pnpm-workspace.yaml` and drop the script. That makes one install, but adhsdk's dev dependencies would join this lockfile.
- 💡 Phase 3: `integrationVitest` dedupes `react` and `react-dom` by default, so a `link:`ed adhsdk package and the test share one React. A reversal is one option default. If `tsc` reports two `@types/react` copies, the fallback is a `paths` entry for `react` in the package's `tsconfig.json`.
- 💡 Phase 3: the peer ranges are the installed adhsdk versions with a caret (`data ^0.1.7`, `ui ^0.1.3`, `auth ^0.1.1`, `crud ^0.1.0`, `resource ^0.1.0`). A reversal widens a string.
- 💡 Phase 3: the pane lists `@adh-integrations/hub-api` as a peer, with `workspace:*` in devDependencies, not as a regular dependency. A reversal moves one line.
- 💡 Phase 3: hub-api imports the four auth helpers from `@adh-sdk/auth/client` and `authedJson`/`authedRequest`/`isNotFound`/`enc` from `@adh-sdk/data`'s root. A reversal changes two import lines.
- 💡 Phase 3: the pane's test setup is a local `src/test/vitest-setup.ts` that clears `getToolkitQueryClient()`, not a path into the submodule. A reversal points `setupFiles` at `../../../../external/adhsdk/packages/web/packages/data/vitest-setup.ts`.
- 💡 Phase 3: hub-mail keeps its own node-environment `vitest.config.ts`, while its tsup config moves to `integrationTsup`. A reversal restores adhsdk's 15-line `tsup.config.ts`.
- 💡 Phase 3: mail-ui keeps the `Desktop*` type names and the `--desktop-*` CSS variables, so Phase 7 changes only specifiers. A reversal is a rename in three files.
- 💡 Phase 3: mail-ui's source sits flat in `src/`, not in `model/` and `apps/`. A reversal moves two files.
- 💡 Phase 3: `adh/hub/integrations` lands at `cookbook/integrations/hub-api` with its UUID kept, so its rdid changes. A reversal is `cookr rename`.
- 💡 Phase 3: the adhsdk recipe's `versions/1.1.0/` snapshot is not carried over. adhsdk keeps it until Phase 8. A reversal copies the folder.
- 💡 Phase 3: `.versionr.json` adds `core` along with the four new packages, and leaves out the `packages/web` workspace root. A reversal deletes one entry.
- 💡 Phase 3: the mail-ui root goes into `.cookr.json` through `cookr adopt`'s additive merge, so `prompt extract` can see the component. A reversal is a `cookr adopt` that drops it; adopt refuses a conflicting root, so a hand edit is never needed.

- 💡 Phase 3: adhsdk's `@adh-sdk/data` `src/integrations/` is not frozen; instead Phase 6 diffs hub-api against it and syncs any change before consumers move (a Phase 6 checklist item). Freezing would mean editing adhsdk, which this phase leaves unchanged. A reversal drops that one item.
- 💡 Phase 3: the pane gets its own recipe (`integrations/pane`, Task 10), so every Phase 3 package is covered by cookr. A reversal is `cookr` removing the recipe and the root.

## Open questions

None.
