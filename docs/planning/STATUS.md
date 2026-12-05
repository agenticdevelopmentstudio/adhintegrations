# adhintegrations — status

Read this first. It is the handoff note for the adh-split work, which moved
integrations and features out of adhsdk into adhintegrations and adhfeatures.

Derived from: `ce5dda8..67bd6e0` on this repo's `main` (adhintegrations 0.1.0 → 0.1.13),
the merged ranges in the checklist header, and the decisions in the notes.

## Where things are

- **Design:** [three-repo split design](../superpowers/specs/2026-12-03-three-repo-split-design.md),
  plus one design per phase in [`docs/superpowers/specs/`](../superpowers/specs/).
- **Checklist (9 phases):** [adh-split checklist](../superpowers/plans/2026-12-03-adh-split.md).
  The source of truth for what is done; its header lists every merged range in every repo.
  The progress page is rendered from it.
- **Decisions and evidence, by phase:** [adh-split notes](../superpowers/plans/2026-12-03-adh-split-notes.md).
- **Plans:** one per phase in [`docs/superpowers/plans/`](../superpowers/plans/).
- **Session records:** [`docs/sessions/`](../sessions/).

## Done

Phases 1–7 and 9 are done and merged; Phase 8 is done except the Temporal runtime check.

- **This repo** holds the integrations tier: `ADHIntegrationsCore`, `Mail`, `Gmail`,
  `HubMail`, `HubMailBridge` and `GmailUI` (macOS and iOS) in Swift; `@adh-integrations/core`,
  `hub-api`, `hub-mail`, `mail-ui` and `pane` on the web; `catalog/providers.json`; the
  integrations recipes (moved from adhsdk with their UUIDs).
- **adhfeatures** holds the four web features, built against one adhsdk copy.
- **adhsdk** no longer holds the moved code, recipes, `.cookr.json` roots or tiers (Phase 8,
  adhsdk `77e77d34d..056ecbda8`).
- **Consumers moved:** temporaltoolkit, temporalapp, olyloapp, stenographer, adkitchen,
  roosterapp, adh-daemon, monitr and the website repos import the new names;
  `tools/find_consumers.py` finds no consumer of an old name.
- **Phase 9 (tests)** ran every repo's scoped tests to a passing run, reviewed each branch's
  fixes at `--cr medium`, and landed them (`proj wt merge --no-squash`).

### Fixed while landing (Phase 9)

- **proj committed a family link as a submodule pointer.** A family-linked submodule is a
  symlink; `proj wt merge` staged it as a 120000 entry in place of the gitlink. adtoolkit
  PR #108 makes proj leave family links alone everywhere it walks submodules (merge, rebase,
  the generated-tree check, nested pointer commits) while still gating the recorded pointer.
  The fix runs from adtoolkit's source; `./install` has not been run.
- **adhfeatures** main briefly held that broken pointer; PR #4 repaired it (`1395be8`).
- **family links and git:** a linked family repo now gets `update=none`, `active=false`,
  `ignore=dirty` and the repo-wide `fetch.recurseSubmodules=false` (adh-tools'
  `family_links.py`, PR #63, fanned out to the four site repos). Without `ignore=dirty`, a
  site's `git add` fails with "expected submodule path … not to be a symbolic link".
  `ignore=all` was rejected: it hides a moved pointer and the link's typechange.

## Open

- **Gmail runtime check (⏸, yours).** The built temporald would sync against the same Gmail
  account and database as the installed daemon, so checking Gmail sync and reads in temporald
  and Temporal.app needs either an install or a side-by-side run — your choice. The cutover
  code is merged and builds; only this check is outstanding.
- **whatsnow review f2/f3 (❓, yours).** `/v1/feature_flags` honours `?current=true`, but
  adhbackend's public v1 spec does not declare `current`. Whether it should is a product
  decision in adhbackend; it blocks nothing here.
- **Make adhintegrations and adhfeatures private again (with you).** They are public so
  consuming builds can fetch them. Going private needs each consumer's `GH_SUBMODULE_TOKEN`
  (the 11 site repos' Vercel projects and any CI) given read access, checked with a fresh
  build of each site.
- **Install the fixed proj** (adtoolkit `./install`), which needs your go-ahead.
- **temporaltoolkit's `adh-split-phase-6` branch** is stale; deleting it needs your OK.
- **Tests the Phase 1 recipes name but nothing backs yet** wait on two decisions (a descriptor
  `id`, frozen TypeScript constants); six product questions stay open as pending Design
  Decisions in the Phase 1 recipes. They are the user's to settle.

## Things a fresh session needs

- `teambench` is not on PATH. Run it from
  `~/Development/projects/myagenticteams/teamtesting/.venv/bin/teambench`.
- **Building and testing:** see AGENTS.md's build entry points. In short:
  - Swift: `python3 tools/xcgen.py`, then
    `cc-xcbuild --test --project packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj <scheme>`.
  - Web: `python3 tools/adhsdk_web.py` first (it builds adhsdk's `@adh-sdk/*` packages in the
    submodule), then `pnpm --dir packages/web install|build|lint|test`.
  - Python tools: `python3 -m pytest tools/`.
- **The vitest preset dedupes only React-bound libraries.** A second React reached through
  CommonJS requires or linked `@adh-sdk` packages broke ~300 pane and feature tests in Phase 9;
  `integrationVitest` and adhfeatures' `featureVitest` keep identical dedupe blocks, pinned by
  `packages/web/packages/vitest.preset.test.ts`.
- **Exit 3 means adhbackend is missing.** Without adhbackend,
  `tools/sync_catalog.py --check` checks only that the committed copy is well formed, then
  exits 3. Treat exit 3 as "not verified against the source", not as a failure.
