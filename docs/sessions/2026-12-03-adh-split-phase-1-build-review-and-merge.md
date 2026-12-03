# Session: adh-split Phase 1 — building, reviewing and merging the adhintegrations foundation

- **Date:** 2026-12-03
- **Session:** `421cdc4d-b6e0-46b9-b247-6b5cc9f7cc21`
- **Branch:** `adh-split-phase-1`, `docs-update-inia`

## Orientation

This session built Phase 1 of the 9-phase adh-split checklist. That phase
turns adhintegrations into a working repo with adhsdk's conventions, a shared
core in Swift and TypeScript, a provider catalog synced from adhbackend, and
the tools to find consumers.

The session ran under the development-playbook: progress on, auto on,
subagent-driven, and review `--cr medium`. It reviewed the branch, fixed every
finding, recorded the answer key, and merged with `/mwt no-squash` (PR #1, now
`7a89889` on `main`). Phase 2, the Apple integrations, is next.

## Decisions

- **abstractr's cross-language duplicate check was fixed in abstractr, not
  worked around in this repo.**
  - **What happened:** abstractr refused `AuthMethod.swift` and
    `IntegrationDescriptor.swift`, because the TypeScript tier already
    exported those names.
  - **Why it was wrong:** the Swift and TypeScript twins share names by design.
  - **The user's ruling:** a name in another language is not a duplicate.
  - **The fix:** adtoolkit PR #88 (abstractr 0.1.25) counts a name as a
    duplicate only in a language the new file can import.
  - **Rejected:** merging the two core tiers into one to dodge the check, and
    setting `CC_ALLOW_ABSTRACTR=1`, which the user had not authorized.
- **The review fixes land as separate commits.** The branch merged with
  `/mwt no-squash`, so each review fix stays its own commit with its
  `Review-Finding:` line. That keeps the reviewed commit (ea37519) and its
  answer key reproducible in teamtestingdata.
- **`sync_catalog.py --check` exits 3 without adhbackend (finding f3).** It
  still checks that the committed copy is well formed. Exit 3 means "not
  verified against the source", not a failure. Neither alternative was good:
  - a silent pass would hide that nothing was compared;
  - a hard failure would block every machine that has no adhbackend checkout.
- **Swift `missingProviders` reports each id once, in first-seen order (f6).**
  That matches the TypeScript version.
- **The web catalog test runs under `// @vitest-environment node`.**
  - Under jsdom, `import.meta.url` is not a `file:` URL, so the suite had
    never run.
  - The review did not catch this.
  - The test reads a file from disk, so node is the right environment.
- **One swept-in commit was split rather than amended.**
  - **What happened:** a concurrent fix subagent's commit (f2) picked up f5's
    files.
  - **The fix:** the branch was rebuilt from a backup branch, with f2 and f5
    committed separately. An empty diff against the backup proved nothing
    was lost.
  - **Why it mattered:** one finding per commit is what makes the answer key
    valid.

## Open threads

- **Six product questions stay pending** as Design Decisions in the Phase 1
  recipes. They are the user's to settle:
  - a TypeScript `parseAuthMethod`;
  - Kotlin's handling of an unknown string;
  - a descriptor `id`;
  - frozen TypeScript constants;
  - whether an absent web UI flag reads as false;
  - Swift `missingProviders`.
- **Some tests the recipes name are not written yet.** The notes list them
  under "Phase 1: recipes".
- **Phase 2 has not started.** Its design and plan come first, in a new `/cwt`
  worktree.
- **A cookr gap:** cookr lint wants a 1.0.0 history row, but `cookr bump`
  writes the first row at 1.0.1. That is cookr's to fix.

## Pointers

- **Status:** [STATUS](../planning/STATUS.md).
- **Checklist:** [adh-split checklist](../superpowers/plans/2026-12-03-adh-split.md).
- **Notes:** [adh-split notes](../superpowers/plans/2026-12-03-adh-split-notes.md).
- **Design:** [three-repo split design](../superpowers/specs/2026-12-03-three-repo-split-design.md).
- **Review:** `2026-12-03-live-claude-claude-opus-5-5-1bcd` in teamtestingdata,
  answer key `88c6856`.
