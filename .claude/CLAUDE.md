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
| `packages/apple/ADHIntegrations/` | XcodeGen project: `project.yml` (source of truth; the `.xcodeproj` is generated, never committed), `Core/` (`ADHIntegrationsCore`), `Tests/` (`ADHIntegrationsCoreTests`) |
| `packages/web/` | pnpm workspace: `packages/web/packages/` holds `core` (`@adh-integrations/core`), `hub-api`, `hub-mail`, `mail-ui` and `pane`; hub-api and pane `link:` built `@adh-sdk/*` packages from `external/adhsdk` |
| `catalog/` | `providers.json`, adhbackend's provider catalog (generated content, committed) |
| `tools/` | `xcgen.py`, `sync_catalog.py`, `find_consumers.py`, `adhsdk_web.py`, each with a `*_test.py` beside it |
| `cookbook/` | cookr format-2 cookbook, `rdid: adhintegrations`; depends on adhsdk's cookbook |
| `external/adhsdk` | adhsdk submodule, read-only here |
| `android/`, `windows/` | platform slots, no code yet |
| `docs/` | specs and plans (`docs/superpowers/`), `docs/planning/STATUS.md`, `docs/sessions/` |

The repo root has no `package.json`. Each platform folder is its own build root.
Tiers are declared in `.abstractr.json` (`abstractr map`).

## Build / run

```bash
git submodule update --init external/adhsdk           # adhsdk, needed by the Apple project and the web packages
python3 ~/Library/Developer/SharedPackages/.tools/externalpackages.py install   # the shared Swift packages (first time: clone github.com/agenticdevelopmentstudio/externalpackages, run setup/install)
python3 tools/xcgen.py                                # checks adhsdk + packages, sets ADHSDK_ROOT, runs xcodegen
cc-xcbuild ADHIntegrationsCore                        # macOS and iOS
python3 tools/adhsdk_web.py                           # installs and builds adhsdk's @adh-sdk/* web packages (their dist/), needed before the web build
cd packages/web && pnpm install && pnpm build         # web workspace (after adhsdk_web.py)
python3 tools/sync_catalog.py --check                 # catalog/providers.json is current (exit 3: no adhbackend, shape checked only)
python3 tools/find_consumers.py                       # which repos use the old/new module names
```

Run xcodegen only through `tools/xcgen.py`, never by hand: it points
`ADHSDK_ROOT` at a consumer's sibling `../adhsdk` when this repo is checked out
inside a consumer's `external/`, and at `external/adhsdk` otherwise. A candidate
counts only when it holds every `${ADHSDK_ROOT}/` path `project.yml` references.
When adhsdk's hub client sources (git-ignored there) are missing, xcgen runs
adhsdk's `AgenticDeveloperHubClient/scripts/generate.py`, and exits 2 if that
fails. It also exits 2 when a Swift package `project.yml` names under
`~/Library/Developer/SharedPackages/` is missing, and prints the install
command; a package missing from externalpackages' `packages.json` is added there
(`externalpackages.py pin`), never pinned here.

The web build needs adhsdk's web packages built first. hub-api and pane `link:`
`@adh-sdk/*` from `external/adhsdk`, and those packages' `types` and `import`
exports point at `dist/`, so on a fresh checkout `pnpm build` and `pnpm lint`
fail in hub-api and pane until `python3 tools/adhsdk_web.py` has run. It writes
only adhsdk's git-ignored `node_modules/` and `dist/`; re-run it after the
submodule pointer moves. Its stdout is one JSON object (`"ok"`, the steps, and
an `"error"` when a step could not start); it exits 2 when the submodule is
not checked out. Scripts are
Python, never shell. Recipes, `.cookr.json` and `cookbook/index.json` change only
through the `cookr` CLI.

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
