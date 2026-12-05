# Session: adh-split — building, testing and landing the three-repo split

- **Date:** 2026-12-03 to 2026-12-04
- **Session:** `421cdc4d-b6e0-46b9-b247-6b5cc9f7cc21`
- **Branch:** `adh-split-phase-1`, `docs-update-inia`, `adh-split-phase-2` … `adh-split-phase-8`, `adh-split-phase-8-guard`, `adh-split-tests`, `adh-split-followup`, `adh-split-t6-docs`, `docs-update-becram`

## Orientation

This session built the 9-phase adh-split checklist: integrations moved out of
adhsdk into adhintegrations, the web features into adhfeatures, every consumer
repo moved to the new names, and adhsdk was cleaned of the moved code. Each phase
had its own worktree, `--cr medium` review and `/mwt no-squash` merge (PRs #1–#13
here, plus branches in the other repos the checklist header names). The session ran under the
development-playbook: progress on, auto on, subagent-driven.

Where it stands: every phase is merged. Phase 9 ran each repo's scoped tests to
a pass, reviewed and fixed them, and landed them. Only the Gmail runtime check in
Temporal waits, on the user's choice of install or side-by-side run. The current
state is in [STATUS](../planning/STATUS.md).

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
- **Review fixes land as separate commits.** Every branch merged with
  `/mwt no-squash`, so each review fix stays its own commit with its
  `Review-Finding:` line. That keeps each reviewed commit and its answer key
  reproducible in teamtestingdata.
- **`sync_catalog.py --check` exits 3 without adhbackend (Phase 1 f3).** It
  still checks that the committed copy is well formed. A silent pass would hide
  that nothing was compared; a hard failure would block every machine without
  adhbackend.
- **Swift `missingProviders` reports each id once, in first-seen order (f6).**
- **The web catalog test runs under `// @vitest-environment node`**: under
  jsdom, `import.meta.url` is not a `file:` URL, so the suite had never run.
- **One swept-in commit was split rather than amended** (a concurrent fix
  subagent's f2 commit picked up f5's files); one finding per commit is what
  makes the answer key valid.
- **Temporal's Gmail cuts over last (the user's plan).** Build the new
  integration, leave Temporal alone, then switch it over, check it and merge it.
- **adhintegrations and adhfeatures are public for now (the user's call).**
  Consumers' builds fetch them without tokens; a follow-up makes them private
  and gives the consuming projects tokens.
- **Recipe prose changes go through a new `cookr edit`** (the user's request),
  so cookr lints each change as it is made. `.cookr.json` roots are removed with
  `cookr unroot`, which checks what the root still claims.
- **The vitest presets dedupe only React-bound libraries.** Deduping every
  declared third-party package (the first Phase 9 fix) was narrowed in review;
  adhintegrations' and adhfeatures' dedupe blocks are kept identical.
- **proj skips family links in every submodule walk, but still gates their
  recorded pointer.** A first fix only skipped them in the merge; its review
  found the rebase, generated-tree and nested-pointer paths, and that the skip
  bypassed the reachability gate (adtoolkit PR #108).
- **family links set `ignore=dirty`.** A site's `git add` of the family gitlink
  ran `git status` inside the symlinked family repo and failed.
  - **Rejected: `ignore=all`.** It also stops the error but hides a moved
    pointer and the link's typechange, which the site must still see.
  - **Rejected: per-submodule `fetchRecurseSubmodules = false`** for the
    related fetch failure; only the repo-wide `fetch.recurseSubmodules = false`
    stops it.
- **Questions to the user go one at a time, open-ended** (the user's
  instruction), never as a menu.

## Open threads

- **Gmail runtime check (blocks the last Phase 8 item):** install the built
  temporald, or run it side by side with the installed one? The user's call.
- **whatsnow review f2/f3:** should `current` become a declared parameter of
  adhbackend's public v1 `/v1/feature_flags`? Blocks nothing here.
- **Make the two repos private again**, with `GH_SUBMODULE_TOKEN` read access for
  every consumer, checked by a fresh build of each site.
- **The fixed proj is not installed**; adtoolkit `./install` waits on the user.
- **temporaltoolkit's stale `adh-split-phase-6` branch** waits on the user's OK
  to delete.
- **Six product questions stay pending** as Design Decisions in the Phase 1
  recipes: a TypeScript `parseAuthMethod`; Kotlin's handling of an unknown
  string; a descriptor `id`; frozen TypeScript constants; whether an absent web
  UI flag reads as false; Swift `missingProviders`.
- **A cookr gap:** cookr lint wants a 1.0.0 history row, but `cookr bump`
  writes the first row at 1.0.1. That is cookr's to fix.

## Pointers

- **Status:** [STATUS](../planning/STATUS.md).
- **Checklist:** [adh-split checklist](../superpowers/plans/2026-12-03-adh-split.md)
  (its header holds every merged range).
- **Notes:** [adh-split notes](../superpowers/plans/2026-12-03-adh-split-notes.md).
- **Design:** [three-repo split design](../superpowers/specs/2026-12-03-three-repo-split-design.md)
  and the per-phase designs beside it.
- **Reviews:** in teamtestingdata; Phase 1 is
  `2026-12-03-live-claude-claude-opus-5-5-1bcd` (answer key `88c6856`), the
  family_links fix is `2026-12-05-live-claude-claude-opus-5-5-0c2f`.
