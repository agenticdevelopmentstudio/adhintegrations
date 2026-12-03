# adhintegrations — status

Read this first. It is the handoff note for the adh-split work, which moves
integrations and features out of adhsdk into adhintegrations and adhfeatures.

## Where things are

- **Design:** [three-repo split design](../superpowers/specs/2026-12-03-three-repo-split-design.md).
- **Checklist (9 phases):** [adh-split checklist](../superpowers/plans/2026-12-03-adh-split.md).
  This is the source of truth for what is done. The progress page is rendered from it.
- **Working notes and decisions:** [adh-split notes](../superpowers/plans/2026-12-03-adh-split-notes.md).
- **Phase 1 plan:** [Phase 1 plan](../superpowers/plans/2026-12-03-adh-split-phase-1.md).

## Done

**Phase 1, the adhintegrations foundation.** It merged to `main` through PR #1
and landed as commits `ce5dda8..7a89889`, with versionr at `adhintegrations 0.1.0`.
The repo now holds:

- adhsdk's conventions: AGENTS.md, `.abstractr.json`, `.cookr.json`, a format-2
  cookbook, versionr, and the `android/` and `windows/` slots;
- the `external/adhsdk` submodule;
- `ADHIntegrationsCore` in Swift (macOS and iOS) and `@adh-integrations/core`
  in TypeScript;
- `catalog/providers.json` and the scripts `tools/sync_catalog.py`,
  `tools/find_consumers.py` and `tools/xcgen.py`;
- the recipes for the core types.

`/code-review medium` found 9 problems. Each was fixed in its own commit and
recorded as the answer key in teamtestingdata. The details are in the notes,
under "Phase 1: code review".

## Open

- **Phase 2 is next.** The Apple integrations move into adhintegrations. Its
  design and plan come first.
  - The work goes through the development-playbook.
  - It runs in its own `/cwt` worktree.
  - Execution is subagent-driven.
  - The review is `--cr medium`.
- **Tests the Phase 1 recipes name but nothing backs yet.** The notes list
  them under "Phase 1: recipes". Two of them wait on decisions: a descriptor
  `id`, and frozen TypeScript constants.
- **Six product questions** stay open as pending Design Decisions in the
  Phase 1 recipes. They are the user's to settle. They are never settled by
  an agent.

## Things a fresh session needs

- `teambench` is not on PATH. Run it from
  `~/Development/projects/myagenticteams/teamtesting/.venv/bin/teambench`.
- **Building and testing:**
  - Swift: `cc-xcbuild --test --project packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj ADHIntegrationsCore`.
  - Web: `pnpm --dir packages/web --filter @adh-integrations/core lint|build|test`.
  - Python tools: `python3 -m pytest tools/`.
- **Exit 3 means adhbackend is missing.** Without adhbackend,
  `tools/sync_catalog.py --check` checks only that the committed copy is well
  formed, then exits 3. Treat exit 3 as "not verified against the source", not
  as a failure.
