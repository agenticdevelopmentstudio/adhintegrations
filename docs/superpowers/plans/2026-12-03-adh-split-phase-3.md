# adh-split Phase 3 — web integrations move into adhintegrations Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `@adh-integrations/hub-api`, `pane`, `hub-mail` and `mail-ui` build in adhintegrations' own pnpm workspace with `@adh-sdk/*` as peer dependencies; adhsdk is unchanged.

**Architecture:** Four packages beside Phase 1's `core` under `packages/web/packages/`, on the existing `integrationTsup`/`integrationVitest` presets. `@adh-sdk/*` is a peer, satisfied in this workspace by `link:` into `external/adhsdk`, whose own workspace a Python script installs and builds (ignored output only). Recipes move through cookr with their UUIDs.

**Tech Stack:** TypeScript 5.7, pnpm 9.15.9, tsup 8, vitest 4, cookr 0.23.10, abstractr 0.1.25, versionr.

**Design:** `docs/superpowers/specs/2026-12-03-adh-split-phase-3-design.md`.

## Global Constraints

- Build and type-check only: run no `vitest`/`pnpm test` and no code review. `lint` (`tsc --noEmit`) and `build` are allowed and required.
- `external/adhsdk` and temporaltoolkit are read-only: copy from them, never edit their tracked files. Only `tools/adhsdk_web.py` writes there, and only ignored `node_modules/` and `dist/`.
- Recipes, `.cookr.json` and `cookbook/index.json` change only through the `cookr` CLI. Never set `CC_ALLOW_ABSTRACTR`; fix a placement finding instead.
- Scripts are Python. Git commands are plain and separate; `git add` your new paths, then `git commit --only <your paths> -F <scratch file>` ending `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; push after each task.
- Never bump a version.
- `R` below is the worktree root; `A` is `external/adhsdk/packages/web/packages`; `T` is `~/Development/projects/shared/temporaltoolkit/packages/web/packages/desktop`.

## Waves

As `playbook_waves.py` computes them (it serializes tasks that name the same file or command):

- Wave 1: Task 1.
- Wave 2: Task 2. Wave 3: Task 3. Wave 4: Task 4 (each package task runs `pnpm install`, which rewrites `packages/web/pnpm-lock.yaml`, so they run one at a time).
- Wave 5: Tasks 5 and 7.
- Wave 6: Tasks 6 and 8.
- Wave 7: Task 10 (it runs `cookr adopt` and `cookr update` after Task 8's, since both rewrite `.cookr.json` and `cookbook/index.json`).
- Wave 8: Task 9.

---

### Task 1: tiers, the dedupe option and the adhsdk web script

**Depends on:** none
**Files:**
- Modify: `.abstractr.json`
- Modify: `packages/web/packages/vitest.preset.ts`
- Create: `tools/adhsdk_web.py`, `tools/adhsdk_web_test.py`

- [ ] **Step 1:** Add four tiers to `.abstractr.json`, after `web-integrations-core`, each `shared: true`, with `paths`, `depends_on` and `holds` exactly as the design's Tiers table (`web-integrations-hub-api`, `web-integrations-pane` → hub-api + web-toolchain, `web-integrations-hub-mail`, `web-integrations-mail-ui`). Append `adhsdk_web.py (installs and builds adhsdk's web workspace inside the submodule, ignored output only)` to `repo-tools`' `holds`. Run `abstractr map` and check the four tiers are listed.
- [ ] **Step 2:** In `vitest.preset.ts`, add `dedupe?: string[]` to `integrationVitest`'s options and return `resolve: { dedupe: opts.dedupe ?? ['react', 'react-dom'] }` beside `test`. Add a comment: a `link:`ed `@adh-sdk` package resolves by real path into `external/adhsdk`, so without this it loads adhsdk's React. Core's config is unchanged.
- [ ] **Step 3:** Write `tools/adhsdk_web.py` (argparse, `--version`, `--json` default output, `--root` defaulting to the repo root):
  - fail with exit 2 and `{"error": ...}` when `external/adhsdk/packages/web/package.json` is missing ("run git submodule update --init external/adhsdk");
  - run `pnpm install --frozen-lockfile` in `external/adhsdk/packages/web`;
  - run `pnpm --filter '@adh-sdk/auth...' --filter '@adh-sdk/crud...' --filter '@adh-sdk/data...' --filter '@adh-sdk/resource...' --filter '@adh-sdk/ui...' run build` there;
  - print `{"steps": [{"cmd": [...], "exit": n}], "ok": bool}`, exit 0 only when every step did; stop at the first failing step.
  Keep the package list one module-level tuple (`ADHSDK_PACKAGES`).
- [ ] **Step 4:** Write `tools/adhsdk_web_test.py` (unittest, `subprocess.run` mocked): the two commands and their cwd; the `...` filter per package; exit 2 and the error JSON with no submodule; a failing install skips the build.
- [ ] **Step 5:** Run `python3 tools/adhsdk_web.py` for real; it must print `"ok": true`. Then `git -C external/adhsdk status --porcelain` prints nothing. Commit and push.

### Task 2: `@adh-integrations/hub-api`

**Depends on:** 1
**Files:**
- Create: `packages/web/packages/hub-api/` (`package.json`, `tsconfig.json`, `tsconfig.build.json`, `tsup.config.ts`, `vitest.config.ts`, `src/index.ts`, `src/integrations.ts`, `src/wire.ts`)
- Create: `packages/web/packages/hub-api/src/__tests__/integrations.test.ts`, `src/__tests__/oauth-state.test.ts`, `src/__tests__/v1-fetch.ts`
- Modify: `packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** Copy core's `tsconfig.json`, `tsconfig.build.json`, `tsup.config.ts` and `vitest.config.ts` into `hub-api/`. `package.json` is core's with `name: @adh-integrations/hub-api`, `version: 0.1.0`, a description ("Client for the hub's /api/integrations: provider catalog, provider configs, connections, OAuth state."), `peerDependencies` `{"@adh-sdk/auth": "^0.1.1", "@adh-sdk/data": "^0.1.7"}` and devDependencies adding `"@adh-sdk/auth": "link:../../../../external/adhsdk/packages/web/packages/auth"` and the same for `data`.
- [ ] **Step 2:** Copy `A/data/src/integrations/{integrations.ts,wire.ts,index.ts}` to `hub-api/src/`. Replace `integrations.ts`'s two imports from `../http` and `../client-helpers` with `import { authedJson, authedRequest, enc, isNotFound } from "@adh-sdk/data";` and `import { decodeBase64UrlJson, listAllV1, unixToIso, withV1Query } from "@adh-sdk/auth/client";`. Nothing else changes.
- [ ] **Step 3:** Copy `A/data/src/integrations/__tests__/integrations.test.ts` → `src/__tests__/integrations.test.ts` (specifier `../../__tests__/v1-fetch` → `./v1-fetch`), `A/data/src/__tests__/oauth-state.test.ts` → `src/__tests__/oauth-state.test.ts` (`../integrations/integrations` → `../integrations`), and `A/data/src/__tests__/v1-fetch.ts` → `src/__tests__/v1-fetch.ts`.
- [ ] **Step 4:** `abstractr check packages/web/packages/hub-api/src/integrations.ts --new` exits 0 (fix placement on any finding). `cd packages/web && pnpm install`; `pnpm --filter @adh-integrations/hub-api run lint`; `pnpm --filter @adh-integrations/hub-api run build`. Commit and push.

### Task 3: `@adh-integrations/pane`

**Depends on:** 2
**Files:**
- Create: `packages/web/packages/pane/` (copy of `A/features/integrations/`: `package.json`, `sources.css`, `tsconfig.json`, `tsconfig.build.json`, `tsup.config.ts`, `vitest.config.ts`, the 20 sources and 19 tests under `src/`)
- Create: `packages/web/packages/pane/src/test/vitest-setup.ts`, `packages/web/packages/pane/src/__tests__/exports.test.ts`
- Modify: `packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** Copy the 45 files (no `node_modules`, no `dist`). Check counts: 20 non-test `.ts`/`.tsx`, 19 `*.test.*`.
- [ ] **Step 2:** `package.json`: name `@adh-integrations/pane`, version `0.1.0`; keep `exports` (`.`, `./sources.css`, `./oauth-callback`, `./parse`), `files`, `sideEffects` and `dependencies`. Move the five `@adh-sdk/*` from `dependencies` to `peerDependencies` (`auth ^0.1.1`, `crud ^0.1.0`, `data ^0.1.7`, `resource ^0.1.0`, `ui ^0.1.3`) beside `next`/`react`/`react-dom`, add peer `"@adh-integrations/hub-api": "^0.1.0"`; devDependencies gain the five as `link:../../../../external/adhsdk/packages/web/packages/<name>` and `"@adh-integrations/hub-api": "workspace:*"`, the rest of adhsdk's dev list unchanged.
- [ ] **Step 3:** `tsconfig.json` extends `../../tsconfig.base.json`; `tsconfig.build.json` is core's. `tsup.config.ts`: `import { integrationTsup } from '../tsup.preset'; export default integrationTsup(['src/index.ts', 'src/parse-path.ts', 'src/IntegrationsOAuthCallback.tsx'])`. `vitest.config.ts`: `integrationVitest({ setupFiles: ['./src/test/vitest-setup.ts'] })`.
- [ ] **Step 4:** Write `src/test/vitest-setup.ts`: `import { afterEach } from 'vitest'`, `import { getToolkitQueryClient } from '@adh-sdk/data/query'`, `afterEach(() => getToolkitQueryClient().clear())`, with a comment naming adhsdk's `data/vitest-setup.ts` as its origin.
- [ ] **Step 5:** Rename in `src/` and `sources.css`: every `@adh-sdk/data/integrations` → `@adh-integrations/hub-api` (37 lines: imports, 14 `vi.mock`, the `importOriginal` type at `IntegrationsOAuthCallback.test.tsx:51`, the comment at `destinations.ts:35`); `@adh-sdk/integrations` → `@adh-integrations/pane` (`index.ts:1`, `parse-path.ts:16`, `sources.css:1,8`). Afterwards `grep -rn "@adh-sdk/data/integrations\|@adh-sdk/integrations" packages/web/packages/pane` prints nothing.
- [ ] **Step 6:** Write `src/__tests__/exports.test.ts`: read `../../package.json`; for `./parse`, `./oauth-callback` and `./sources.css`, assert the `development` (or plain string) target exists on disk; import `../parse-path` and `../IntegrationsOAuthCallback` and assert each named export the barrel comments promise is defined (`IntegrationsOAuthCallback`, and `parse-path`'s exports).
- [ ] **Step 7:** `abstractr check packages/web/packages/pane/src/IntegrationsPane.tsx --new` exits 0. `cd packages/web && pnpm install`; `pnpm --filter @adh-integrations/pane run lint`; `pnpm --filter @adh-integrations/pane run build`; `ls packages/web/packages/pane/dist` shows `index.js`, `parse-path.js`, `IntegrationsOAuthCallback.js`. If `lint` reports two `@types/react` copies, add `"paths": {"react": ["./node_modules/@types/react"]}` to the pane's `tsconfig.json` and say so in the commit message. Commit and push.

### Task 4: `@adh-integrations/hub-mail`

**Depends on:** 3
**Files:**
- Create: `packages/web/packages/hub-mail/` (copy of `A/hub-mail/`: `package.json`, `tsconfig.json`, `tsconfig.build.json`, `tsup.config.ts`, `vitest.config.ts`, `src/hub-mail-client.ts`, `src/hub-mail-client.test.ts`, `src/index.ts`, `src/snapshot.ts`, `src/types.ts`)
- Modify: `packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** Copy the 10 files. `package.json`: name `@adh-integrations/hub-mail`, version `0.1.0`, `clean` becomes core's `node -e` rmSync one-liner; everything else as adhsdk's.
- [ ] **Step 2:** `tsconfig.json` extends `../../tsconfig.base.json`. `tsup.config.ts` becomes `integrationTsup(['src/index.ts'])`. `vitest.config.ts` stays adhsdk's (node environment, `include: ['src/**/*.test.ts']`).
- [ ] **Step 3:** `abstractr check packages/web/packages/hub-mail/src/hub-mail-client.ts --new` exits 0. `cd packages/web && pnpm install`; `pnpm --filter @adh-integrations/hub-mail run lint`; `pnpm --filter @adh-integrations/hub-mail run build`. Commit and push.

### Task 5: `@adh-integrations/mail-ui`

**Depends on:** 4
**Files:**
- Create: `packages/web/packages/mail-ui/` (`package.json`, `tsconfig.json`, `tsconfig.build.json`, `tsup.config.ts`, `vitest.config.ts`, `src/index.ts`, `src/mail-browser-model.ts`, `src/mail-browser-view.tsx`)
- Create: `packages/web/packages/mail-ui/src/mail-browser-model.test.ts`, `src/mail-browser-view.test.tsx`, `src/__tests__/hub-mail-fit.test.ts`
- Modify: `packages/web/pnpm-lock.yaml`

- [ ] **Step 1:** Core's config files; `package.json` name `@adh-integrations/mail-ui`, version `0.1.0`, peers `react ^19`, `react-dom ^19`; devDependencies add `react`, `react-dom` `^19.2.7`, `@types/react 19.2.18`, `@types/react-dom 19.2.3`, `@testing-library/react`, `@testing-library/jest-dom`, `"@adh-integrations/hub-mail": "workspace:*"`.
- [ ] **Step 2:** Copy `T/src/model/mail-browser-model.ts` → `src/mail-browser-model.ts`, `T/src/model/mail-browser-model.test.ts` → `src/mail-browser-model.test.ts`, `T/src/apps/mail-browser-view.tsx` → `src/mail-browser-view.tsx` (`../model/mail-browser-model` → `./mail-browser-model`). Reword the comments that name "adhsdk's `HubMailClient`" to `@adh-integrations/hub-mail`'s, and "recipe: email-app" to the `mail-ui` recipe. Names and CSS variables unchanged.
- [ ] **Step 3:** `src/index.ts` re-exports `DesktopMailAccount`, `DesktopMailMessageSummary`, `DesktopMailMessage`, `DesktopMailClient`, `MailBrowserState` (types), `INITIAL_MAIL_BROWSER_STATE`, `MAIL_BROWSER_PAGE_SIZE`, `MailBrowserModel` and `MailBrowserView`.
- [ ] **Step 4:** Write `src/mail-browser-view.test.tsx` (testing-library, a fake `DesktopMailClient` returning fixed accounts and messages): the empty-accounts sentence when `accounts()` is empty; account buttons and `aria-current` after a click; a message click shows its subject, `From:`, `To:` and body; a rejecting `messages()` shows `role="alert"` text; "Select a message to read it." before any choice.
- [ ] **Step 5:** Write `src/__tests__/hub-mail-fit.test.ts`: `import type { HubMailClient } from '@adh-integrations/hub-mail'`, `import type { DesktopMailClient } from '../mail-browser-model'`, `expectTypeOf<HubMailClient>().toMatchTypeOf<DesktopMailClient>()`. If `tsc` rejects it, report the mismatching member; do not loosen `DesktopMailClient`.
- [ ] **Step 6:** `abstractr check packages/web/packages/mail-ui/src/mail-browser-model.ts --new` exits 0. `cd packages/web && pnpm install`; `pnpm --filter @adh-integrations/mail-ui run lint`; `pnpm --filter @adh-integrations/mail-ui run build`; then `pnpm -r build` exits 0. Commit and push.

### Task 6: the web versionr products

**Depends on:** 5
**Files:**
- Modify: `.versionr.json`

- [ ] **Step 1:** Run `versionr --json init --dry-run --force`. Append its entries for `core`, `hub-api`, `pane`, `hub-mail` and `mail-ui` (each `path` `packages/web/packages/<name>`, `format: package_json`, `file` its `package.json`) to `.versionr.json` exactly as printed; leave out the `packages/web` workspace root and the renamed root product it also prints.
- [ ] **Step 2:** `versionr check` exits 0; `versionr show` lists all seven products at `0.1.0`/their current versions. Commit and push.

### Task 7: the `adh/hub/integrations` and `hub-mail-web-client` recipes

**Depends on:** 2, 4
**Files:**
- Create (through cookr): `cookbook/integrations/hub-api/` (source folder), `cookbook/integrations/hub-api.md`
- Modify (through cookr): `cookbook/index.json`, `cookbook/integrations/hub-mail-web-client/`

- [ ] **Step 1:** Copy `external/adhsdk/cookbook/adh/hub/integrations.md` to the scratch directory. In the copy, prefix the two `related` UUIDs (`39a7192e-7e1e-4e93-b615-312a5ddf69b0`, `87ca0139-6cd0-46dd-a9fb-40ad3406f175`) with `eb43aec5-c57d-48c2-acc5-f3ebae99aec1/`, and change the three `packages/web/packages/data/src/integrations/*.ts (adhsdk)` references to `packages/web/packages/hub-api/src/*.ts`. Leave the `cookbook:00bf1936-…` links as they are.
- [ ] **Step 2:** `cookr convert <scratch copy> --out cookbook/integrations/hub-api`; `cookr compile --target doc cookbook/integrations/hub-api`; `cookr update`. `cookr id 45c318d7-dd3e-491c-8811-eb2a3d79bca9` resolves to the new path (UUID kept).
- [ ] **Step 3:** `cookr implements 45c318d7-dd3e-491c-8811-eb2a3d79bca9 packages/web/packages/hub-api/src/ --platform web`; `cookr bump 45c318d7-dd3e-491c-8811-eb2a3d79bca9 patch` (Change History: "Moved from adhsdk with @adh-integrations/hub-api"); `cookr confirm 45c318d7-dd3e-491c-8811-eb2a3d79bca9 --platform web`.
- [ ] **Step 4:** Read `packages/web/packages/hub-mail/src/` against `hub-mail-web-client` 1.2.1's requirements; if they match, `cookr confirm 6b0f3c52-8e47-4d1a-9a35-2f7c1d9e4a60 --platform web`. A mismatch is reported, not fixed in the recipe.
- [ ] **Step 5:** `cookr validate` passes and `cookr check --branch` no longer lists `hub-mail-web-client`. Commit and push.

### Task 8: the `mail-ui` recipe

**Depends on:** 5, 7
**Files:**
- Modify (through `cookr adopt`): `.cookr.json`
- Create (through cookr): `cookbook/integrations/mail-ui/` (source folder), `cookbook/integrations/mail-ui.md`
- Modify (through cookr): `cookbook/index.json`

- [ ] **Step 1:** `cookr adopt --rdid adhintegrations --root packages/web/packages/mail-ui/src:web:ui:integrations/mail-ui`; `git diff .cookr.json` shows only the added root.
- [ ] **Step 2:** `cookr prompt extract mail-ui --out-dir <scratch>/briefs`. Dispatch one writer subagent (`claude-sonnet-4-6`) on the brief to write `cookbook/integrations/mail-ui.md`, relating `integrations/mail/mail-browser-model` and `hub-mail-web-client`, with conformance vectors drawn from the six model tests and the view test. Then the brief's verify pass in a second subagent.
- [ ] **Step 3:** `cookr convert cookbook/integrations/mail-ui.md`; `cookr update`; `cookr implements mail-ui packages/web/packages/mail-ui/src/ --platform web`; `cookr confirm mail-ui --platform web`.
- [ ] **Step 4:** `cookr validate` passes; `cookr status` shows 0 uncovered under `packages/web/packages/mail-ui/src`. Commit and push.

### Task 10: the `pane` recipe

**Depends on:** 3, 8
**Files:**
- Modify (through `cookr adopt`): `.cookr.json`
- Create (through cookr): `cookbook/integrations/pane/` (source folder), `cookbook/integrations/pane.md`
- Modify (through cookr): `cookbook/index.json`

- [ ] **Step 1:** `cookr adopt --rdid adhintegrations --root packages/web/packages/pane/src:web:ui:integrations/pane`; `git diff .cookr.json` shows only the added root.
- [ ] **Step 2:** `cookr prompt extract pane --out-dir <scratch>/briefs`. Dispatch one writer subagent (`claude-sonnet-4-6`) on the brief to write `cookbook/integrations/pane.md`, relating `integrations/hub-api` and the `adh/hub` recipes it calls, with conformance vectors drawn from the pane's own tests and its `./sources.css`, `./oauth-callback` and `./parse` exports. Then the brief's verify pass in a second subagent.
- [ ] **Step 3:** `cookr convert cookbook/integrations/pane.md`; `cookr update`; `cookr implements pane packages/web/packages/pane/src/ --platform web`; `cookr confirm pane --platform web`.
- [ ] **Step 4:** `cookr validate` passes; `cookr status` shows 0 uncovered under `packages/web/packages/pane/src`. Commit and push.

### Task 9: notes and checklist

**Depends on:** 1, 6, 8, 10
**Files:**
- Modify: `docs/superpowers/plans/2026-12-03-adh-split-notes.md`, `docs/superpowers/plans/2026-12-03-adh-split.md`

- [ ] **Step 1:** Add a "Phase 3" section to the notes: what moved, file counts, the `adhsdk_web.py` prerequisite, the dedupe option, anything a task reported (a `paths` fallback, a fit-test mismatch, a `hub-mail-web-client` mismatch).
- [ ] **Step 2:** Mark the Phase 3 items done in the checklist; copy any design 💡 line the checklist's assumptions do not already hold. Commit and push.
