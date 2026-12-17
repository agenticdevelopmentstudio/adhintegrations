# adhintegrations

Project-specific Claude instructions.

## Development types

- python
- swift
- typescript

## Layout

See [AGENTS.md](../AGENTS.md) for the full orientation.

| Path | Holds |
|---|---|
| `packages/apple/ADHIntegrations/` | XcodeGen project: `project.yml` (source of truth; the `.xcodeproj` is generated, never committed), one folder per module (`Core/`, `Mail/`, `Gmail/`, `HubMail/`, `HubMailBridge/`, `GmailUI-macOS/`, `GmailUI-iOS/`) and `Tests/`; AGENTS.md maps folders to targets |
| `packages/web/` | pnpm workspace: `packages/web/packages/` holds `core` (`@adh-integrations/core`), `hub-api`, `hub-mail`, `mail-ui` and `pane`; hub-api and pane `link:` built `@adh-sdk/*` packages from `external/adhsdk` |
| `catalog/` | `providers.json`, adhbackend's provider catalog (generated content, committed) |
| `tools/` | `xcgen.py`, `sync_catalog.py`, `find_consumers.py`, `adhsdk_web.py`, `phase8_leftovers.py`, each with a `*_test.py` beside it, plus `cookbook_project_test.py` and `sharedbuilds_declaration_test.py` |
| `.sharedbuilds.json` | the web build `sharedbuilds` makes (hand-written, checked by `tools/sharedbuilds_declaration_test.py`) |
| `cookbook/` | format-3 cookbook project (`cookbook/cookbook.json`), `rdid: adhintegrations`; depends on adhsdk's cookbook |
| `external/adhsdk` | adhsdk submodule, read-only here |
| `android/`, `windows/` | platform slots, no code yet |
| `docs/` | specs and plans (`docs/superpowers/`), `docs/planning/STATUS.md`, `docs/sessions/` |

The repo root has no `package.json`. Each platform folder is its own build root.
Tiers are declared in `.abstractr.json` (`abstractr map`).

## Build / run

The build commands, in order, are AGENTS.md's **Build entry points**. Two rules
that bite:

- Run xcodegen only through `python3 tools/xcgen.py`, never by hand; it sets
  `ADHSDK_ROOT` and checks adhsdk and the shared Swift packages. A package
  missing from externalpackages is added there (`externalpackages.py pin`),
  never pinned here.
- Run `python3 tools/adhsdk_web.py` before the web build, and again after the
  submodule pointer moves; without it `pnpm build`/`lint` fail in hub-api and pane.

Scripts are Python, never shell. Recipes, `cookbook/cookbook.json` and `cookbook/index.json`
change only through the `cookbook-project` CLI.

<!-- versionr:begin -->
## Versioning (versionr) — MANDATORY

This repo is versioned by **versionr** (`/versionr`). Versions are `major.minor.revision`.

- **A branch bumps once, as its last commit, when it merges.** `proj wt merge` runs
  `versionr bump --branch --commit` for you; never bump a version by hand while you work,
  and never bump per commit. A branch that already bumped a product is left alone.
- **A release bumps the minor** (zeroing revision): `versionr release --product NAME`.
- **Major bumps only when the user explicitly asks** (zeroing minor and revision):
  `versionr bump major --product NAME --user-requested-major`.
- **Every CLI answers `--version`** with its product's version; `versionr check` verifies.
- Products and where each keeps its version: `.versionr.json` (`versionr show`).
<!-- versionr:end -->
