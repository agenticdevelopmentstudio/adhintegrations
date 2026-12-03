# Splitting integrations and features out of adhsdk

Date: 2026-12-03
Repos: adhsdk, adhintegrations (this repo), adhfeatures

## Why

adhsdk is meant to hold reusable components: buttons, clients, stores, sync engines. Over time it also gathered whole features and the integrations with outside services (Gmail, the hub's integrations pane, hub mail). The integrations are the problem we see first. Four adhsdk web feature packages import the integrations pane, so the integrations cannot move out of adhsdk without taking those features with them.

The owner's decisions:

- **adhintegrations** holds the client side of ADH integrations: shared code and shared UI for any hub client that wants to use an integration. The backend side stays in adhbackend.
- **adhfeatures** (probably private) holds features shared across the apps and websites. It sits above both adhsdk and adhintegrations and uses both.
- **adhsdk** keeps only reusable components.
- The first version **moves what exists**. Redesigning the integrations comes after the move.

## Goals

1. Three tiers, with dependencies pointing downward only: adhsdk, then adhintegrations, then adhfeatures. No repo imports from a repo above it.
2. Every integration module that exists today lives in adhintegrations, on Apple (iOS and macOS) and web. Its recipes move with it.
3. The four web features that import the integrations pane live in adhfeatures.
4. A shared integration abstraction exists in Swift and in TypeScript, so that every integration describes itself the same way.
5. Every consumer builds against the new repos, and adhsdk no longer contains the moved code or its recipes.
6. Both new repos follow adhsdk's conventions: cookbook, abstractr tiers, versionr, AGENTS.md, and Python scripts.

## Non-goals

- **Redesigning any integration.** The five-part model (connection, data sync, operational UI, configuration UI, model access) arrives as types only. Existing code declares which parts it has, and nothing is rewritten to fit it.
- **Windows and Android.** Each gets a README that marks the slot, and no code.
- **Backend changes.** adhbackend's connectors, workers, actions and MCP tool source stay where they are.
- **A hub ingest path for on-device sync.** Integrations such as Apple Notes, which sync through AppleScript on a Mac, have nowhere to send their data today: adhbackend has no device-ingest endpoint. The abstraction can describe such an integration (`sync: device`), but building the ingest path is later work.
- **Renaming adhsdk's own targets.** `AgenticDeveloperHubSDK…` names that stay in adhsdk keep their names until adhsdk's own reorganization.
- **Moving features beyond the four that cause the cycle.** The rest of `packages/web/packages/features/` (31 packages) moves later, one batch at a time.

## Anti-goals (what would make this a failure even if it builds)

- A consumer is left on a mix: some of the moved code from adhsdk and some from the new repos, so two copies of a type or a React context exist at runtime.
- Two Xcode paths reach the same adhsdk project in one app's build graph. This gives the "Multiple commands produce" error.
- A recipe is lost, or its links stop resolving.
- adhsdk is deleted from before every consumer has moved. Deleting it would break a build that nobody is watching.

## Constraints found in the code

- **Apple wiring.** Consumers reference adhsdk's Xcode project through `projectReferences`, at a path into the superproject's top-level `external/adhsdk`. Xcode identifies a project by its path. TemporalDesktop (`temporaltoolkit/packages/apple/TemporalDesktop/project.yml`) climbs out of its own repo to reach the app's `external/adhsdk` for this reason, and so a standalone clone of temporaltoolkit does not build.
- **Web wiring.** Consumers wire adhsdk web packages in as follows:
  - Each site links a package with `"@adh-sdk/x": "link:../external/adhsdk/packages/web/packages/..."`.
  - The submodule is its own pnpm workspace, and the consumer's workspace excludes `external/**`.
  - Packages ship `dist/` (built by `websites/tools/build_shared_deps.py`), and an export condition named `development` serves `src/` instead.
  - Vitest inlines and dedupes `/^@adh-sdk\//` along with React.
- **The site assembler** (`adhsdk/packages/web/packages/site-template/tools/assemble_site.py:1063`, `toolkit_packages`) builds `transpilePackages` from the site's `link:` dependencies. It also follows `workspace:` dependencies, but only through manifests in adhsdk's own workspace.
- **The macOS mail UI depends on the macOS framework, and the macOS framework links back to integrations:**
  - `macOS/Features/Integrations/` (8 files) builds on `ComposableSettings.*` and `RefusalFeedback`. Both live inside `AgenticDeveloperHubSDKMacOS`.
  - `AgenticDeveloperHubSDKMacOS` links `AgenticDeveloperHubSDKIntegrations` (`project.yml:259`).
  - No other macOS source file imports that module, so that link exists only for the folder that is moving.
  - `AgenticDeveloperHubSDKMacOSTests` also links it (`project.yml:1527`). The reason is `Tests/AgenticDeveloperHubSDKMacOSTests/Integrations/`: five files that test the moving macOS UI with `@testable import`. The integrations targets also appear in two aggregate lists (`project.yml:2192`, `2292-2293`) and have their own scheme (`2528` and the lines after it).
- **The four web features are leaves.** No other adhsdk web package depends on `adh-billing`, `adh-products`, `adh-site-homes` or `shipr`. That was checked with a dependents walk over adhsdk's workspace manifests (`webdeps.py`, which found no dependents). Moving them leaves no adhsdk package pointing up at adhfeatures. They may still import adhsdk features that stay, which is a downward edge.
- **Visibility.** adhsdk is public. adhintegrations and adhfeatures are private (`gh repo view`), and so are adhubwebsite and adhplaceholders. Nothing has CI (no `.github/` in adhsdk, temporaltoolkit or adhubwebsite), so every build clones with the owner's own credentials, and private submodules need no extra wiring.
- **The integration data module.** `@adh-sdk/data/src/integrations/` (`integrationsApi` and the wire types) is used only by `@adh-sdk/integrations`. That was checked with a grep across `packages/web/packages`.
- **Temporal's mail browser has no other dependencies:**
  - On the web, `mail-browser-view.tsx` and `mail-browser-model.ts` import only React and each other.
  - On iOS, `EmailTouchViewControllers.swift` imports only UIKit and `AgenticDeveloperHubSDKMail`.

## Approaches

**A. Copy, repoint, then delete (chosen).**
1. The new repos get copies of the code while adhsdk keeps its own.
2. Consumers move over one repo at a time, each in its own branch.
3. adhsdk deletes its copies once nothing uses them.

Every step leaves every repo building, and each consumer's move can be reviewed and reverted on its own. The cost is a period with two copies of the code. During that period a change to the moved code has to land in the new repo, and adhsdk's copy is frozen (see Rollout).

**B. Move everything in one coordinated change.**
Move the code, repoint all consumers and delete from adhsdk together. There is never a second copy. But one change spans 47 repos that carry an adhsdk submodule, about 40 site package files and 9 Apple projects. One failing consumer blocks all of them, and the change cannot be reverted piece by piece. It goes against small, reversible decisions.

**C. Keep the code in adhsdk and fill the pane through a slot the host provides.**
I proposed this before adhfeatures existed. adhsdk's features would take the integrations pane as an injected slot instead of importing it. This breaks the cycle without a new repo, but features would still live in adhsdk. That goes against the owner's decision that adhsdk holds components only. Superseded.

## The design

### Tiers and names (decided by the owner)

| | adhintegrations | adhfeatures |
|---|---|---|
| Swift Xcode project | `ADHIntegrations` | `ADHFeatures` |
| Swift targets | `ADHIntegrations…` | `ADHFeatures…` (none in v1) |
| Web scope | `@adh-integrations/*` | `@adh-features/*` |

### What moves where

**Apple, into `packages/apple/ADHIntegrations/` (one XcodeGen `project.yml`):**

| New target | From | Platforms |
|---|---|---|
| `ADHIntegrationsCore` | new: the shared abstraction types | macOS, iOS |
| `ADHIntegrationsMail` | `AgenticDeveloperHubSDKMail` | macOS, iOS |
| `ADHIntegrationsGmail` | `AgenticDeveloperHubSDKIntegrations` (Auth, Gmail, MCP, Service, Store, Support) | macOS |
| `ADHIntegrationsHubMail` | `AgenticDeveloperHubSDKHubMail` | macOS, iOS |
| `ADHIntegrationsHubMailBridge` | `AgenticDeveloperHubSDKHubMailBridge` | macOS, iOS |
| `ADHIntegrationsGmailUI-macOS` | adhsdk `macOS/Features/Integrations/` (settings panel, Gmail settings, mail browser) | macOS |
| `ADHIntegrationsGmailUI-iOS` | temporaltoolkit `DesktopApps/Email/EmailTouchViewControllers.swift` | iOS |

- Each target's test target moves with it: `…IntegrationsTests`, `…HubMailTests` and `…HubMailBridgeTests`, along with their fixtures. The five files in `Tests/AgenticDeveloperHubSDKMacOSTests/Integrations/` become `ADHIntegrationsGmailUI-macOSTests`. In step 4, adhsdk's `MacOSTests` drops its link to integrations, and the moved targets leave the aggregate lists and lose their scheme. *(My call: the tests go with the code they test.)*
- Each target keeps its current dependencies, renamed to match.
- `ADHIntegrationsGmailUI-macOS` depends on `AgenticDeveloperHubSDK/AgenticDeveloperHubSDKMacOS` for `ComposableSettings` and `RefusalFeedback`.
- In adhsdk, `AgenticDeveloperHubSDKMacOS` drops its link to the integrations framework. That removes the only upward edge.
- temporaltoolkit's `EmailApp.swift` stays in temporaltoolkit. It is the desktop-app wrapper around the browser, and it imports the moved targets.

**Web, into `packages/web/` (its own pnpm workspace, the same toolchain as adhsdk: pnpm 9, tsup, `tsconfig.base.json` and the vitest presets copied from adhsdk):**

| New package | From |
|---|---|
| `@adh-integrations/core` | new: the shared abstraction types |
| `@adh-integrations/hub-api` | `@adh-sdk/data` `src/integrations/` (`integrationsApi`, the wire types) |
| `@adh-integrations/pane` | `@adh-sdk/integrations` (`packages/features/integrations`), including the `./sources.css`, `./oauth-callback` and `./parse` exports |
| `@adh-integrations/hub-mail` | `@adh-sdk/hub-mail` |
| `@adh-integrations/mail-ui` | temporaltoolkit `desktop/src/apps/mail-browser-view.tsx` and `model/mail-browser-model.ts` |

**Into adhfeatures `packages/web/`:**

| New package | From |
|---|---|
| `@adh-features/billing` | `@adh-sdk/adh-billing`, including `./claim` |
| `@adh-features/products` | `@adh-sdk/adh-products` |
| `@adh-features/site-homes` | `@adh-sdk/adh-site-homes`, including the subpath exports (`/shipr` and the rest) |
| `@adh-features/shipr` | `@adh-sdk/shipr`, including `./sources.css` |

Each package keeps its public exports, so a consumer's change is the import specifier and nothing else.

### The shared abstraction (types only in v1)

In both languages there is one descriptor per integration. The descriptor names the integration's catalog provider id (the ids in adhbackend's `PROVIDER_CATALOG`) and declares which of the five parts it has:

```swift
public struct IntegrationDescriptor: Sendable, Hashable {
    public let provider: String                // catalog id, e.g. "gmail"
    public let connection: ConnectionPart?     // auth method(s): oauth, api_key, app_password, github_app, plaid_link, device
    public let sync: SyncPart?                 // where it runs: .backend or .device
    public let operationalUI: Bool             // ships a UI for using the data (e.g. the mail browser)
    public let configurationUI: Bool           // ships a UI for connecting and configuring
    public let modelAccess: ModelAccessPart?   // how models reach the data, e.g. MCP tool names
}
```

```ts
export interface IntegrationDescriptor {
  provider: string
  connection?: { authMethods: AuthMethod[] }
  sync?: { location: 'backend' | 'device' }
  operationalUI?: boolean
  configurationUI?: boolean
  modelAccess?: { mcpTools?: string[] }
}
```

`AuthMethod` copies adhbackend's union (`'oauth'|'oauth_instance'|'plaid_link'|'api_key'|'app_password'|'github_app'`, in `src/adh/src/integration/`), plus `'device'` for integrations that need no hub credential. v1 ships two descriptors that match what exists: Gmail mail and hub mail.

A test in each language checks that every descriptor's `provider` appears in `catalog/providers.json`, which is checked in. `tools/sync_catalog.py` regenerates that file from adhbackend's `providers/catalog.ts` and fails when the checked-in copy is stale. A misspelled id therefore fails the build, and drift from adhbackend shows up the next time the sync runs. *(My call: a checked-in copy, so adhintegrations does not need adhbackend checked out to build.)*

### How consumers wire the new repos

Each new repo is added to a consumer as a submodule beside the consumer's adhsdk, wherever that is: `external/adhintegrations` in apps, and `websites/external/adhintegrations` in the website repos. The same goes for adhfeatures.

A nested consumer such as temporaltoolkit, which is itself inside an app, reaches the app's top-level `external/adhintegrations`. It does this the same way it reaches the app's adhsdk today, so the app's build graph sees one path to each project. *(My call: this follows TemporalDesktop's existing rule.)*

**Apple: one path to adhsdk.**
- adhintegrations carries its own `external/adhsdk` submodule, so it builds and tests on its own.
- Its `project.yml` names adhsdk's project through one variable, `${ADHSDK_ROOT}`. A Python wrapper, `tools/xcgen.py`, sets that variable and runs xcodegen:
  - It points at the superproject's sibling `../adhsdk` when adhintegrations is checked out inside a consumer's `external/`.
  - Otherwise it points at its own `external/adhsdk`.
- Inside an app, adhintegrations' project therefore references the app's own adhsdk, and the build graph never sees a second path. This keeps the standalone build that TemporalDesktop gave up.
- *The builder confirms in phase 1 that XcodeGen expands environment variables in `projectReferences.path`. If it does not, the wrapper writes the path into a generated `project.local.yml` that `project.yml` includes.*

**Web: a single copy of each `@adh-sdk` package.**
- Within the new repos' own workspaces, packages depend on adhsdk packages through `link:` into `external/adhsdk`.
- When published to a consumer, `@adh-sdk/*` becomes a **peer dependency**, and the consumer's build resolves every `@adh-sdk/*` import to the consumer's own linked copy. This is the treatment `REACT_DEDUP_DEPS` already gives React:
  - **Vitest:** `resolve.alias` plus dedupe.
  - **Next:** a matching webpack and turbopack alias in the config that `site-template` generates.
- Without this, `@adh-integrations/pane` would load a second `@adh-sdk/data` from `external/adhintegrations/external/adhsdk`, which gives two module instances.
- The alias goes in every bundler that builds across a `link:`: Vitest and Next in the sites (through `site-template`), and temporaltoolkit's desktop web package. A test proves that only one copy loads: one in `site-template`'s own tests, and one in temporaltoolkit. The new repos' own tests have a single adhsdk of their own, so they need no alias. *(My call.)*
- `assemble_site.py`'s `toolkit_packages` learns to follow `workspace:`/`link:` dependencies through the new repos' manifests as well. It then emits the `@adh-integrations/*` and `@adh-features/*` names in `transpilePackages`.

**Shared build step.** `build_shared_deps.py` in each website builds adhsdk, then adhintegrations, then adhfeatures, in that order.

### Recipes

- **adhintegrations' cookbook.** `cookbook/cookbook.json` is format 2 with a new UUID, `rdid: adhintegrations`, and platforms apple, web, android and windows. `.cookr.json` depends on adhsdk's cookbook at `external/adhsdk/cookbook`.
- **adhfeatures' cookbook** has its own new UUID, and its `.cookr.json` depends on both adhsdk and adhintegrations.
- **The 31 recipes under adhsdk `cookbook/integrations/`** move to adhintegrations, along with `adh/hub/integrations` (with hub-api).
  - Their links are internal to the set, except for four recipes that point at recipes staying in adhsdk:
    - `integrations-settings-panel` links to the three `ui/settings/*` recipes.
    - `store/integrations-schema` links to `data/storage/database`.
    - `hub-mail` links to `data/sync/hub-sync-transport` and `data/sync/sync-engine`.
    - `cli/mail-command-line` links to `html-text`.
  - Those become cross-cookbook links through the dependency.
- **The move goes through cookr** (`cookr relink`, `cookr rename`, `cookr check`), never by editing `index.json` by hand. *The builder first checks whether cookr can keep an artifact's UUID when it moves between cookbooks.* If it can, the links survive as they are. If it cannot, new artifacts are created, adhsdk's originals are retired in step 4, and every link is relinked.
- **New recipes**, so that every module has one:
  - `@adh-integrations/core`, `mail-ui` and `ADHIntegrationsGmailUI-iOS`, plus the two descriptors.
  - In adhfeatures: billing, products, site-homes and shipr. None of these has a recipe today.
- Consumers whose `.cookr.json` depends on adhsdk's cookbook (temporaltoolkit, adhubwebsite) add dependencies on the new cookbooks for the moved recipes they reference.

### Repo conventions for both new repos

- **AGENTS.md** copies adhsdk's rules:
  - Platform folders are the build roots, and the root has no `package.json`.
  - `project.yml` is the source of truth for the Xcode project. Run xcodegen through `tools/xcgen.py`.
  - Generated code is not committed.
  - Scripts are Python.
- **`.abstractr.json`** declares one tier per Apple target group and per web package, plus `repo-meta`, `component-recipes` and an opaque `vendored-adhsdk` tier for `external/`.
- **`.versionr.json`** (`versionr adopt`) lists one product per Xcode project and per web package.
- **`.gitignore`** adds `node_modules/`, `DerivedData/` and `*.xcodeproj` (generated). The existing unanchored `dist/` and `build/` entries stay.
- **`.claude/CLAUDE.md`** is rewritten with the real layout and build commands.
- **`android/README.md` and `windows/README.md`** mark the platform slots.

### Rollout (each step is one or more playbook phases, landing in order)

1. **adhintegrations.**
   - Scaffold the repo, add the adhsdk submodule, copy the code, rename it, and add the core abstraction and the recipes.
   - It builds and tests on its own.
   - From this point adhsdk's copies are frozen: any fix goes to adhintegrations.
2. **adhfeatures.** Scaffold it, then copy and rename the four web packages, which now import `@adh-integrations/pane`. It builds and tests on its own.
3. **Consumers, one repo per branch:**
   - Swift:
     - temporaltoolkit: `EmailApp`, and its web desktop package imports `@adh-integrations/mail-ui`; delete its own mail browser copies.
     - temporalapp: about 20 files import the frameworks.
     - olyloapp.
   - Swift, links only: adkitchen, stenographer, roosterapp, adh-daemon and monitr link the frameworks but import nothing. They drop the links instead of repointing.
   - Web:
     - adhubwebsite: both `site/` and `websites/agenticdeveloperhub/`.
     - adhmarketing: the integrations, billing and products sites, plus 31 sites through `site-homes`.
     - shiprwebsite.
     - whatsnowwebsite (hub-mail).
     - adhplaceholders (9 sites).
     - The six sites whose generated `next.ts` lists the moved packages: toolkit, team, docs, community, cookbook and research.
   - Each consumer also bumps its adhsdk submodule to the commit that carries the `assemble_site.py` change.
4. **adhsdk cleanup.** Once a scan across `~/Development/projects` finds no consumer of the moved names, do the following in adhsdk:
   - delete the moved targets, packages, folders and recipes;
   - drop `AgenticDeveloperHubSDKMacOS`'s link to integrations;
   - remove the moved tiers from `.abstractr.json`;
   - remove the lockfile entries and the comment mentions;
   - keep `site-template`'s generic resolver.

A scan script, `tools/find_consumers.py` in adhintegrations, records each consumer and the names it uses. It drives steps 3 and 4, and it is the check that step 4 waits on. *(My calls, below.)*

- **Its list is the authoritative one.** A consumer it finds that the lists above leave out gets moved without asking.
- **It fails on a mixed repo.** It exits non-zero for any repo that uses both an old name and a new one. A consumer moves all of its uses, Swift and web, in one branch, and that branch is done only when the scan is clean for that repo. This is the check that enforces the anti-goal.
- **It warns on adhsdk drift.** A consumer whose adhsdk checkout does not contain the adhsdk commit that adhintegrations or adhfeatures is pinned to (`git merge-base --is-ancestor`) gets a warning. The fix is to bump the consumer's adhsdk.

## Left to the builder

- Whether XcodeGen expands environment variables in `projectReferences` (see Apple wiring), and which fallback to use.
- Whether cookr can keep a UUID when a recipe moves between cookbooks (see Recipes).
- How to split each step into phases and branches.
- The exact alias syntax for Next and Vitest in `site-template`, provided only one copy of each `@adh-sdk` package loads, and a test proves it.
- Which adhsdk recipes each new recipe links to.

## Resolved

- **`apps/temporalapp-mail-cli-adhsdk`** is a worktree of temporalapp's adhsdk submodule, on the branch `mail-cli-improvements`. The owner said to merge it before the move. Checking showed it had already landed: `git cherry origin/main HEAD` marks all five of its commits as already on adhsdk `main` (for example `8a98a2b3b` matches `a25b6f72e`), and its remote branch has been deleted. Nothing in it is at risk, and step 1 can start from adhsdk `main`.
