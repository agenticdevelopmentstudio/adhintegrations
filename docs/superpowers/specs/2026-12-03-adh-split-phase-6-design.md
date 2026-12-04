# adh-split Phase 6: Apple consumers move

Parent spec: `docs/superpowers/specs/2026-12-03-three-repo-split-design.md`. The relevant parts are the consumer wiring (lines 161-170: nested consumers reach the app's top-level `external/adhintegrations` the way they reach its adhsdk), the rollout (lines 221-226: temporalapp has "about 20 files"; adkitchen, stenographer, roosterapp, adh-daemon and monitr "link the frameworks but import nothing. They drop the links instead of repointing"), `EmailApp.swift` staying in temporaltoolkit (line 106), the iOS views (line 61) and the `find_consumers.py` rules (lines 242-246).
Checklist: `docs/superpowers/plans/2026-12-03-adh-split.md`, Phase 6, lines 82-94.

## Goal

Every Apple consumer builds against `ADHIntegrations…`, and no consumer project names an integrations target in adhsdk.

The work lands in nine repos, each on its own branch `adh-split-phase-6`, created with `proj wt create adh-split-phase-6` in that repo. Each repo merges on its own:

| Repo | Path | What changes |
|---|---|---|
| adhintegrations | `~/Development/projects/shared/adhintegrations` | `tools/xcgen.py` gains `--adhsdk-root`, with tests; the hub-api diff is recorded; notes and checklist |
| temporaltoolkit | `~/Development/projects/shared/temporaltoolkit` | `TemporalDesktop/project.yml` and its committed `.xcodeproj`, `EmailApp.swift`, `DesktopApps.swift`, the iOS views file deleted, two test files, one recipe, one tier description |
| temporalapp | `~/Development/projects/apps/temporalapp` | `external/adhintegrations` added; `external/temporaltoolkit` and `external/adhsdk` advanced; `apple/Temporal/project.yml`, 21 Swift files, `install`, tests, six recipes |
| olyloapp | `~/Development/projects/apps/olyloapp` | `external/adhintegrations` added; `apple/project.yml`, five Swift files, `tools/generate_projects.py` and its test, one tier description |
| adkitchen | `~/Development/projects/apps/adkitchen` | `App/project.yml`: ten embed entries and one comment |
| stenographer | `~/Development/projects/apps/stenographer` | `Apple/Stenographer/project.yml`: two dependency entries and their comment |
| roosterapp | `~/Development/projects/apps/roosterapp` | `Apple/Rooster/project.yml`: one comment |
| adh-daemon | `~/Development/projects/apps/adh-daemon` | `apple/ADHDaemon/project.yml`: two embed entries and their comment |
| monitr | `~/Development/projects/tools/monitr` | `Apple/Monitr/project.yml`: one dependency entry |

adhsdk does not change. Phase 8 deletes its integrations targets and drops `AgenticDeveloperHubSDKMacOS`'s link (checklist line 120).

## What exists today

### The name map (Phase 2)

`tools/consumer_names.json` `swift`:

| Old (adhsdk) | New (adhintegrations) |
|---|---|
| `AgenticDeveloperHubSDKIntegrations` | `ADHIntegrationsGmail` (macOS) |
| `AgenticDeveloperHubSDKMail` | `ADHIntegrationsMail` (macOS, iOS) |
| `AgenticDeveloperHubSDKHubMail` | `ADHIntegrationsHubMail` (macOS, iOS) |
| `AgenticDeveloperHubSDKHubMailBridge` | `ADHIntegrationsHubMailBridge` (macOS, iOS) |

The Phase 2 design adds one more row that the JSON cannot hold, because the old side is a whole framework: the integrations UI inside `AgenticDeveloperHubSDKMacOS` (adhsdk `macOS/Features/Integrations/`: `IntegrationsSettingsPanel`, `GmailSettingsModel`, `GmailSettingsView` and `Mail/{MailBrowserModel, MailBrowserViewController, MailMessageListViewController, MailReaderViewController, MailSidebarViewController}`) becomes module `ADHIntegrationsGmailUI`. Two targets build that module: `ADHIntegrationsGmailUI-macOS` (adhintegrations `packages/apple/ADHIntegrations/project.yml:329`) and `ADHIntegrationsGmailUI-iOS` (`:440`, `PRODUCT_NAME: ADHIntegrationsGmailUI`). The iOS target holds the five `EmailTouch…` types, one per file, all public (`GmailUI-iOS/*.swift`).

In adhintegrations, `ADHIntegrationsMail` and `ADHIntegrationsHubMailBridge` are single targets with `supportedDestinations: [macOS, iOS]` (`project.yml:114-116`, `:243-245`), so a consumer names the same target on both platforms, as it does with adhsdk's `AgenticDeveloperHubSDKMail` today. `ADHIntegrationsGmail` re-exports Mail (`Gmail/Support/MailReExport.swift:5`), mirroring adhsdk (`project.yml:899`, "Integrations re-exports it").

### What `find_consumers.py` reports today

`python3 tools/find_consumers.py` (saved run: scratchpad `fc.json`) exits 1. `mixed` is `["shared/temporaltoolkit"]`. The Apple consumers of old names:

- **adh-daemon:** `apple/ADHDaemon/project.yml:683` (Integrations), `:687` (Mail).
- **adkitchen:** `App/project.yml` Integrations at 91, 279, 282, 510, 513, 677, 680, 847, 850, 1008, 1011, and Mail at 284, 515, 682, 852, 1013.
- **olyloapp:** HubMail at `apple/OlyloTools/Sources/LiveHubMailClient.swift:4` and `apple/project.yml:131`; HubMailBridge at `LiveHubMailClient.swift:5` and `apple/project.yml:129`; Mail at `LiveHubMailClient.swift:6`, `OlyloTools/Sources/MailTools.swift:2`, `OlyloTools/Sources/OlyloTools.swift:2`, `OlyloTools/Tests/Fakes.swift:2`, `OlyloTools/Tests/OlyloToolsTests.swift:2`, and `apple/project.yml:124,154`.
- **roosterapp:** `Apple/Rooster/project.yml:76` (Integrations), `:77` (Mail).
- **stenographer:** `Apple/Stenographer/project.yml:296,297` (Integrations), `:300` (Mail).
- **temporalapp** (all under `apple/Temporal/`):
  - HubMail at `project.yml:217,531,656`;
  - HubMailBridge at `App/Sources/AppDelegate.swift:10`, `App/Sources/Mail/HubMail.swift:4`, `App/Sources/Settings/MailSourceSettingsPanel.swift:7`, `iOS/Sources/AppDelegate.swift:2`, `iOS/Sources/HubMail.swift:2`, `iOS/Sources/SettingsViewController.swift:4`, `iOS/Tests/SettingsViewControllerTests.swift:5` and `project.yml:216,523,653`;
  - Integrations at `App/Sources/DaemonControl.swift:4`, `App/Sources/Mail/HubMail.swift:3`, `App/Sources/MyStuff/MyStuffPanes.swift:7`, `App/Sources/Settings/AppSettingsWindow.swift:4`, `MailSourceSettingsPanel.swift:6`, `App/Sources/Settings/UserSettings+App.swift:3`, `App/Tests/DaemonMailClientTests.swift:1`, `App/Tests/MyStuffLayoutTests.swift:3`, `App/Tests/XPCPeerGateTests.swift:1`, `CLI/Sources/AppCLI.swift:2`, `Daemon/Sources/DaemonDelegate.swift:5`, `Daemon/Sources/XPC/UsageXPCService.swift:4`, `DaemonMail/DaemonMailClient.swift:1` and `project.yml:211,269,324,518`;
  - Mail at `project.yml:528,650`.
- **temporaltoolkit** (MIXED): old Integrations at `packages/apple/TemporalDesktop/Sources/DesktopApps/Email/EmailApp.swift:4`, `Tests/TemporalDesktopAppsTests/EmailAppTests.swift:6`, `Tests/TemporalDesktopAppsTests/ScriptedMail.swift:2` and `project.yml:109,147`; old Mail at `Sources/DesktopApps/DesktopApps.swift:1`, `EmailApp.swift:10`, `EmailTouchViewControllers.swift:2` and `project.yml:105,128,154`. Its new names are all web, in the Phase 4 fixture `packages/web/packages/desktop/src/single-sdk-copy.test.ts` (lines 35, 52, 74, 158, 159, 166, 167, 169).
- **monitr:** `Apple/Monitr/project.yml:88` (Integrations).

The web consumers (adhbackend and the website repos) are Phase 7. stderr carried 19 drift warnings; the Apple consumers' adhsdk checkouts "do not know ad3655a3e".

The scanner matches Swift `import` lines and words in `project.yml`, comments included (roosterapp's two hits are a comment). It skips `external`, `.claude/worktrees` and `-deployment` directories (`consumer_names.json` `skipDirs`, `skipPaths`, `skipDirSuffixes`), and `skipPaths` is checked only below the root (`find_consumers.py:189-195`, `:220`), so `--root <a worktree>` scans that worktree. It cannot see a type used through `AgenticDeveloperHubSDKMacOS`, which is not in the map.

### The five link-only repos

None of them imports or uses an integration module. `grep -rlE "import AgenticDeveloperHubSDK(Integrations|Mail|HubMail|HubMailBridge)\b|\b(MailClient|MailRequest|MailResponse|IntegrationsSettingsPanel|MailBrowserViewController|MailBrowserModel|GmailSettings(Model|View)|MailIntegrationService|HubMailService|IntegrationsStore|GoogleAuthorizer)\b" --include='*.swift' --exclude-dir=external --exclude-dir=.claude …` prints nothing for adkitchen, stenographer, roosterapp, adh-daemon and monitr (it prints only olyloapp's five files). Their entries exist only because `AgenticDeveloperHubSDKMacOS` links `AgenticDeveloperHubSDKIntegrations` (adhsdk `project.yml:259`), which links Mail (`:1104`), and Xcode does not embed a framework's own dependencies:

- **adkitchen** `App/project.yml`: in each of five app targets (`App` 172, `ADTerminal` 424, `ADNotes` 592, `ADGit` 758, `ADBrowser` 924), an `embed: true` Integrations entry commented "Linked by `AgenticDeveloperHubSDKMacOS`, imported by no app source" (278-281, 509-512, 676-679, 846-849, 1007-1010) and an `embed: true` Mail entry commented "Linked by `AgenticDeveloperHubSDKIntegrations` (the mail vocabulary), imported by no app source" (282-285, 513-516, 680-683, 850-853, 1011-1014). Line 91 is the comment over the `AppAuth` package: "Linked by AgenticDeveloperHubSDKIntegrations (beneath AgenticDeveloperHubSDKMacOS); no app source imports it."
- **stenographer** `Apple/Stenographer/project.yml`, target `Stenographer` (221): dependencies on Integrations (296) and Mail (300), with the comment "AgenticDeveloperHubSDKMacOS and AgenticDeveloperHubSDKIntegrations both link Mail. ./install's transitive embed copied it in anyway, so only a Debug build run straight from DerivedData stopped in dyld without it" (297-299).
- **roosterapp** `Apple/Rooster/project.yml:75-82`: a comment only, naming Integrations and Mail as examples of frameworks the `EmbedTransitiveFrameworks` template (83-93, adhsdk's `tools/apple/embed_transitive_frameworks.py --xcode`) copies in. roosterapp has no dependency entry on either.
- **adh-daemon** `apple/ADHDaemon/project.yml`, app target `TestClient Config`: `embed: true, link: false` entries for Integrations (683-686) and Mail (687-690), under "The rest of what otool -L shows AgenticDeveloperHubSDKMacOS loading: Displays, Integrations (which loads Mail) and Sparkle" (676-678).
- **monitr** `Apple/Monitr/project.yml`, target `Monitr` (62): a dependency on Integrations (88), in a list that line 73 explains: "AgenticDeveloperHubSDKMacOS links these but Xcode doesn't embed a framework's…".

So deleting the entries alone would leave the apps dying in dyld at launch until Phase 8 removes adhsdk's link. adhsdk's `tools/apple/embed_transitive_frameworks.py` walks the built app's real Mach-O graph and copies in every missing framework from the products directory, failing the build if one is not there (its docstring, lines 1-40). roosterapp (`project.yml:83-93`) and olyloapp (`apple/project.yml`, `EmbedTransitiveFrameworks` template) already use it, and the checked-out `external/adhsdk` of adkitchen, stenographer, adh-daemon, monitr and temporalapp all hold the script (`ls …/external/adhsdk/tools/apple/embed_transitive_frameworks.py`).

Nesting: temporalapp holds `external/roosterapp`; adkitchen holds `external/{roosterapp, adh-daemon}`; stenographer holds `external/roosterapp`. temporalapp includes only roosterapp's `RoosterKit/rooster-kit.yml` (`apple/Temporal/project.yml:9`), which names no integration target (grep). adkitchen builds adh-daemon's `adhd` scheme in its own DerivedData (`App/project.yml:145-152`), not `TestClient Config`. So no parent depends on a nested link-only change, and no wave orders them.

### temporaltoolkit

- `packages/apple/TemporalDesktop/project.yml` (committed with its generated `TemporalDesktop.xcodeproj/project.pbxproj`, `git ls-files`):
  - its one projectReference climbs out to the app: `AgenticDeveloperHubSDK: path: ../../../../../external/adhsdk/…/AgenticDeveloperHubSDK.xcodeproj` (19-29), and the comment says a standalone clone does not build;
  - `TemporalDesktopApps-macOS` (97-118) depends on `AgenticDeveloperHubSDKMail` (105), `AgenticDeveloperHubSDKMacOS` (107) and `AgenticDeveloperHubSDKIntegrations` (109), plus Core, CoreUI and `TemporalDesktop-macOS`;
  - `TemporalDesktopApps-iOS` (120-136) depends on `AgenticDeveloperHubSDKMail` (128) and `AgenticDeveloperHubSDK-iOS`;
  - `TemporalDesktopAppsTests` (138-157) depends on `AgenticDeveloperHubSDKMacOS` (146), `AgenticDeveloperHubSDKIntegrations` (147) and `AgenticDeveloperHubSDKMail` (154).
- `Sources/DesktopApps/Email/EmailApp.swift` (122 lines) imports, under `#if os(macOS)`, AppKit, `AgenticDeveloperHubSDKCoreUI`, `AgenticDeveloperHubSDKIntegrations` and `AgenticDeveloperHubSDKMacOS`; under `#else`, UIKit; then Foundation, `AgenticDeveloperHubSDKMail` and `TemporalDesktop` (1-11). It uses `MailClient`, `MailBrowserViewController(client:)` (67) and its `model.reload()`, `ClosureMenuItemTarget`, `IntegrationsSettingsPanel(client:)` (97) and, on iOS, `EmailTouchAccountsViewController(client:)` with `reload()` (47, 100-114). `ClosureMenuItemTarget` is in adhsdk CoreUI (`CoreUI/ClosureMenuItemTarget.swift:8`), so `AgenticDeveloperHubSDKMacOS` is imported only for the two integration views. No other file in `Sources` or `Tests` except `EmailAppTests.swift` imports it (grep).
- The iOS mail views to delete: **`Sources/DesktopApps/Email/EmailTouchViewControllers.swift`** (248 lines, `#if os(iOS)`, imports UIKit and `AgenticDeveloperHubSDKMail`). It holds `EmailTouchLoadState` (6), `EmailTouchListViewController` (20), `EmailTouchAccountsViewController` (97), `EmailTouchMessagesViewController` (139) and `EmailTouchMessageViewController` (183, `static func text(for:)` at 229). Their public copies are adhintegrations `GmailUI-iOS/EmailTouch{LoadState, ListViewController, AccountsViewController, MessagesViewController, MessageViewController}.swift`, with `public init(client:)` and `public func reload() async` (`EmailTouchAccountsViewController.swift:9`, `EmailTouchListViewController.swift:44`). It is the only file to delete: `ls Sources/DesktopApps/Email` shows `EmailApp.swift` and `EmailTouchViewControllers.swift`.
- `Sources/DesktopApps/DesktopApps.swift:1` imports `AgenticDeveloperHubSDKMail` for `MailClient`.
- Tests: `EmailAppTests.swift` imports `AgenticDeveloperHubSDKMacOS` (4) and `AgenticDeveloperHubSDKIntegrations` (6), and checks `is MailBrowserViewController` / `is IntegrationsSettingsPanel` (36-41); `ScriptedMail.swift:2` imports Integrations and builds a `MailClient` from `MailRequest`/`MailResponse`.
- Recipe `cookbook/desktop/apps/email/email-app/platform-notes.md:5` names `EmailTouchViewControllers.swift`. Tier `apple-temporal-desktop` (`.abstractr.json:55-59`) says it links adhsdk's "Mail, MacOS and Integrations frameworks".

### temporalapp

- `apple/Temporal/project.yml` references adhsdk through the top-level `../../external/adhsdk` (65-68), TemporalDesktop through `../../external/temporaltoolkit/packages/apple/TemporalDesktop/TemporalDesktop.xcodeproj` (87-88), and roosterapp's RoosterKit by `include` (9). The integration entries:
  - `AppTests` (180): Integrations 211, HubMailBridge 216, HubMail 217 (and `AgenticDeveloperHubSDKMacOS` 203);
  - `temporald` (226, `type: tool`): Integrations 269 (embed), and `AgenticDeveloperHubSDKMacOS` 265;
  - `temporal-cli` (306, `type: tool`): Integrations 324 (embed); it does not link `AgenticDeveloperHubSDKMacOS` ("nothing it links may bring in AppKit", 318-319);
  - `Temporal` (386, the app): Integrations 517-520 ("The Integrations settings panel's `MailClient`"), HubMailBridge 523, Mail 528 ("Without it the app dies at launch on a missing @rpath framework"), HubMail 531, all `embed: true`, and `AgenticDeveloperHubSDKMacOS` 476;
  - `Temporal-iOS` (602): Mail 650, HubMailBridge 653, HubMail 656.
- Types used without an integration import, through `AgenticDeveloperHubSDKMacOS` only: `IntegrationsSettingsPanel` in `App/Sources/Desktop/DesktopWindowController.swift` (imports 1-7) and `App/Sources/Settings/AppSettingsWindow.swift`; `MailBrowserViewController` in `App/Sources/Mail/MailWindowController.swift` (imports 1-5) and `App/Sources/MyStuff/MyStuffPanes.swift` (grep for the type names). `DaemonXPCProtocol/Sources/DaemonXPCProtocol.swift` names `MailRequest` only in comments (142, 151; it imports only Foundation).
- `tools/avatar/test_checkouts_in_sync.py` fails when `external/adhsdk` and `external/temporaltoolkit/packages/web/external/adhsdk` differ (`project.yml:62-64`). They agree today: temporalapp pins `external/adhsdk` at `67e3c7089` and `external/temporaltoolkit` at `c9b16894`, whose nested adhsdk is `67e3c7089` (`git ls-tree`).
- temporaltoolkit main is 15 commits past `c9b16894` (`git rev-list --count c9b16894..606838c`), and its nested adhsdk is `ad3655a3e`, which is adhintegrations' pin too (`.git/modules/external/adhsdk/refs/heads/main`). That is 231 adhsdk commits past temporalapp's `67e3c7089` (`git rev-list --count`).
- Builds: `install` runs `xcodegen generate` in `apple/Temporal` (`install:191`), then builds the `BuildAll` scheme of `apple/Temporal.xcworkspace`. The workspace lists Temporal, AgenticDaemon, adhsdk's SDK and hub client projects. DerivedData is `Temporal-<worktree>` through `cc-xcbuild` (`.claude/CLAUDE.md:17-22`). Schemes: `BuildAll` (717), `IconGen` (751), `Temporal-iOS` (758).
- Recipes naming old modules: `cookbook/ios-app/hub-mail.md`, `cookbook/ios-app/hub-mail/platform-notes.md`, `cookbook/app/daemon-control.md`, `cookbook/app/daemon-control/platform-notes.md`, `cookbook/app/mail/hub-mail.md`, `cookbook/app/mail/hub-mail/platform-notes.md` (grep). `.abstractr.json` names none.

### olyloapp

- `apple/project.yml` reaches adhsdk only through the persona toolkit: `AgenticDeveloperHubSDK: path: ../external/agenticpersonatoolkit/external/adhsdk/…` (projectReferences, comment "olylo has no adhsdk, adh-daemon or agenticdaemon of its own: one copy of each, the toolkit's"). It also holds `external/temporaltoolkit`, but only for `WhatsNowEffects`.
- `OlyloTools` (macOS framework) depends on `AgenticDeveloperHubSDKMail` (124), `AgenticDeveloperHubSDKHubMailBridge` (129) and `AgenticDeveloperHubSDKHubMail` (131), all `embed: false`; `OlyloToolsTests` on Mail (154). The apps embed through the `EmbedTransitiveFrameworks` template.
- Five Swift files import old modules (scan above). Nothing in `external/agenticpersonatoolkit` outside its own `external/` imports an integration module or names one in its `apple/*.yml` (grep), so no type crosses into the toolkit.
- `tools/generate_projects.py` runs the toolkit's generator, then `xcodegen generate --spec apple/project.yml` (`commands()`, lines 28-33); `tools/tests/test_generate_projects.py` tests that order (18-54). `*.xcodeproj/` is ignored (`.gitignore:18`).
- `.abstractr.json:21` describes OlyloTools as importing "adhsdk Mail, HubMailBridge, Activity and Database".
- Schemes: `OlyloShell`, `OlyloTools`, `OlyloDefaults`, `olylod`, `olylo`, `OlyloApp`, `OlyloIOS`.

### adhintegrations

- `tools/xcgen.py` `resolve_adhsdk_root` (102-119) tries the consumer's sibling `../adhsdk` when the parent directory is named `external`, then its own `external/adhsdk`, and takes the first that holds every `${ADHSDK_ROOT}/` path. It has no override (grep `environ` finds only `HOME` and the child env, 185, 213). In olyloapp, neither candidate is the persona toolkit's adhsdk, so xcgen would pick adhintegrations' own nested copy: a second path to `AgenticDeveloperHubSDK.xcodeproj`, which fails the build with "Multiple commands produce" (`apple/Temporal/project.yml:52-60` explains the rule).
- **hub-api diff.** `diff -r adhsdk/packages/web/packages/data/src/integrations adhintegrations/packages/web/packages/hub-api/src` shows only the Phase 3 rewrites: the `../http` and `../client-helpers` imports became `@adh-sdk/data` and `@adh-sdk/auth/client` (`integrations.ts:21-22`), and the test's `../../__tests__/v1-fetch` became `./v1-fetch`. hub-api's `__tests__/v1-fetch.ts` is identical to adhsdk's `data/src/__tests__/v1-fetch.ts` (diff exit 0), and `oauth-state.test.ts` differs only in its import (`../integrations`). `git log 5f0f2132a..origin/main` over those paths in adhsdk is empty (origin/main `3499a48cd`); the last commit touching them, `001c7afda` (2026-11-16), is already in `5f0f2132a`. Nothing changed since Phase 3, so nothing is synced.

### The stand-down guard (Phase 2)

`Gmail/Support/AdhsdkIntegrationsCopy.swift` makes `ADHIntegrationsGmail` refuse to start its scheduler (`MailIntegrationService.swift:330`) and refuse every Gmail request (`GmailRESTClient.swift:160`) whenever a loaded image path contains `/AgenticDeveloperHubSDKIntegrations.framework/` (lines 5-20). adhsdk's `AgenticDeveloperHubSDKMacOS` links that framework (`project.yml:259`) until Phase 8. `temporald` links `AgenticDeveloperHubSDKMacOS` (`apple/Temporal/project.yml:265`) and runs `MailIntegrationService` (`Daemon/Sources/DaemonDelegate.swift`, grep); the `Temporal` app links it too (476). So once temporalapp moves, Gmail sync and Gmail reads stop in temporald and the app until Phase 8. `temporal-cli` does not link `AgenticDeveloperHubSDKMacOS`, so its process is not affected. Hub mail never touches Gmail and is not affected. See Open questions.

## Design

### 1. The name map and imports

Each consumer replaces the old module names one-for-one from the table above, in Swift `import` lines and in `project.yml` target names (`AgenticDeveloperHubSDK/AgenticDeveloperHubSDKX` becomes `ADHIntegrations/ADHIntegrationsY`).

A file that uses `MailBrowserViewController`, `MailBrowserModel` or `IntegrationsSettingsPanel` adds `import ADHIntegrationsGmailUI`. Where it still imports `AgenticDeveloperHubSDKMacOS` for other things, both modules declare these names until Phase 8, and an unqualified use is ambiguous. Such a use is written `ADHIntegrationsGmailUI.MailBrowserViewController`. Where the file imported `AgenticDeveloperHubSDKMacOS` only for these views, the import is dropped instead.

`MailClient` and its records from `AgenticDeveloperHubSDKMail` and `ADHIntegrationsMail` are distinct types, so a build graph moves all at once: temporaltoolkit's TemporalDesktopApps is built inside temporalapp, and temporalapp's branch carries the temporaltoolkit pointer that moves it.

### 2. How a consumer gets `external/adhintegrations`

- `git submodule add <adhintegrations origin URL> external/adhintegrations` in temporalapp and olyloapp, pinned to adhintegrations main once Task 1 merges. Only those two repos need it: the five link-only repos gain nothing, and temporaltoolkit reaches the app's checkout by path.
- The nested `external/adhintegrations/external/adhsdk` stays uninitialised: consumers run `git submodule update --init external/adhintegrations`, never `--recursive`. Phase 5's symlink and `ignore = dirty` were for the web workspace and are not needed here.
- One adhsdk per build: `python3 external/adhintegrations/tools/xcgen.py` generates `ADHIntegrations.xcodeproj` (git-ignored in adhintegrations) with `ADHSDK_ROOT` pointing at the app's adhsdk.
  - temporalapp: xcgen's sibling rule picks `external/adhsdk` and prints `ADHSDK_ROOT=../../../../adhsdk`.
  - olyloapp: xcgen gains `--adhsdk-root PATH` (relative to the current directory), and `generate_projects.py` passes `external/agenticpersonatoolkit/external/adhsdk`. The flag replaces the candidate list. When the path lacks a referenced file, xcgen exits 2 with the same message as today.
- XcodeGen reads a referenced `.xcodeproj` while generating, so the ADHIntegrations step runs before the consumer's own `xcodegen`. temporalapp's `install` `build_release()` and olyloapp's `generate_projects.py` `commands()` gain that step first.
- The shared Swift packages that adhintegrations' `project.yml` names (GRDB, AppAuth, swift-openapi-runtime, swift-http-types, swift-openapi-urlsession, Sparkle, FlyingFox, KeyboardShortcuts, lines 54-78) must be installed under `~/Library/Developer/SharedPackages`; xcgen exits 2 and prints the install command when one is missing.

### 3. temporaltoolkit

- `TemporalDesktop/project.yml` gains a projectReference `ADHIntegrations: path: ../../../../../external/adhintegrations/packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj`, with a comment beside the adhsdk one: it climbs to the app's checkout for the same reason.
- `TemporalDesktopApps-macOS`: Mail (105) becomes `ADHIntegrations/ADHIntegrationsMail`; Integrations (109) becomes `ADHIntegrations/ADHIntegrationsGmail`; `AgenticDeveloperHubSDKMacOS` (107) becomes `ADHIntegrations/ADHIntegrationsGmailUI-macOS`; all keep `embed: false`.
- `TemporalDesktopApps-iOS`: Mail (128) becomes `ADHIntegrations/ADHIntegrationsMail`, plus `ADHIntegrations/ADHIntegrationsGmailUI-iOS`.
- `TemporalDesktopAppsTests`: 146, 147 and 154 change the same way.
- `EmailApp.swift`: under `#if os(macOS)`, import `ADHIntegrationsGmail` and `ADHIntegrationsGmailUI` and drop `AgenticDeveloperHubSDKIntegrations` and `AgenticDeveloperHubSDKMacOS`; under `#else`, add `import ADHIntegrationsGmailUI`; `AgenticDeveloperHubSDKMail` becomes `ADHIntegrationsMail`. No other line changes, since both platforms' views keep their names and initialisers.
- Delete `EmailTouchViewControllers.swift`.
- `DesktopApps.swift:1` becomes `import ADHIntegrationsMail`.
- `TemporalDesktop.xcodeproj/project.pbxproj` is regenerated. XcodeGen needs the referenced projects to exist, so it is generated in temporalapp's worktree, where `external/temporaltoolkit` is checked out at this branch, and the pbxproj is copied back into temporaltoolkit's worktree.

### 4. temporalapp

- Add `external/adhintegrations`. Advance `external/temporaltoolkit` to temporaltoolkit's Phase 6 branch, and `external/adhsdk` to the same commit as temporaltoolkit's nested adhsdk (`ad3655a3e`), so `tools/avatar/test_checkouts_in_sync.py` still holds. Run `python3 tools/avatar/sync.py` if that is its job (`project.yml:62-63`); otherwise move the pointer with plain git.
- `apple/Temporal/project.yml`:
  - a projectReference `ADHIntegrations: path: ../../external/adhintegrations/packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj`;
  - `AppTests`: 211, 216 and 217 to `ADHIntegrationsGmail`, `ADHIntegrationsHubMailBridge` and `ADHIntegrationsHubMail`, plus `ADHIntegrationsGmailUI-macOS` (it tests `MyStuffPanes` and the settings window);
  - `temporald`: 269 becomes `ADHIntegrationsGmail` (embed), plus `ADHIntegrationsMail` (embed);
  - `temporal-cli`: 324 the same;
  - `Temporal`: 517-533 become `ADHIntegrationsGmail`, `ADHIntegrationsHubMailBridge`, `ADHIntegrationsMail`, `ADHIntegrationsHubMail` and `ADHIntegrationsGmailUI-macOS`, embedded and signed, with their comments reworded. The app target also takes the `EmbedTransitiveFrameworks` template (roosterapp's shape, `Apple/Rooster/project.yml:83-93`), so adhsdk's Integrations and Mail, which `AgenticDeveloperHubSDKMacOS` still loads, reach `Contents/Frameworks` without being named;
  - `Temporal-iOS`: 650, 653 and 656 become `ADHIntegrationsMail`, `ADHIntegrationsHubMailBridge` and `ADHIntegrationsHubMail`. iOS has no `AgenticDeveloperHubSDKMacOS`, so nothing old stays loaded;
  - reword any comment that names an old module (the scanner reads comments).
- Swift: the 19 import lines listed above, in 17 files, move to the new names. `DesktopWindowController.swift`, `AppSettingsWindow.swift`, `MailWindowController.swift` and `MyStuffPanes.swift` add `import ADHIntegrationsGmailUI` and qualify `ADHIntegrationsGmailUI.MailBrowserViewController` / `ADHIntegrationsGmailUI.IntegrationsSettingsPanel`, because each still imports `AgenticDeveloperHubSDKMacOS` for other things.
- `install`: `build_release()` runs `python3 external/adhintegrations/tools/xcgen.py` before `xcodegen generate` (`install:191`). The `embed_frameworks` walk (roots `Temporal`, `temporald`, `temporal`) already copies whatever the binaries load.
- Recipes: the six recipe files named above, changed through `cookr`.

### 5. olyloapp

- Add `external/adhintegrations`.
- `apple/project.yml`: a projectReference `ADHIntegrations: path: ../external/adhintegrations/packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj`; `OlyloTools` 124, 129 and 131 and `OlyloToolsTests` 154 become `ADHIntegrations/ADHIntegrationsMail`, `…HubMailBridge` and `…HubMail`, still `embed: false`; comments reworded. The apps' `EmbedTransitiveFrameworks` copies the new frameworks in.
- The five Swift files' imports move to `ADHIntegrationsMail`, `ADHIntegrationsHubMail` and `ADHIntegrationsHubMailBridge`.
- `tools/generate_projects.py` `commands()` puts first: `[python, external/adhintegrations/tools/xcgen.py, --adhsdk-root, external/agenticpersonatoolkit/external/adhsdk]`, run with `cwd=REPO` like the other steps. The module docstring says why.
- `.abstractr.json:21`: "adhsdk Mail, HubMailBridge" becomes "adhintegrations Mail, HubMail and HubMailBridge".

### 6. The five link-only repos

Each drops its direct entries, and the app target takes the transitive-embed step where it does not have one:

- **adkitchen:** in each of the five app targets, delete the Integrations and Mail entries and their comments, and add the `EmbedTransitiveFrameworks` template. Reword the `AppAuth` comment (91) without the old module name: it is still linked beneath `AgenticDeveloperHubSDKMacOS`, so the package stays.
- **stenographer:** delete 296-300 (two entries and the comment between them) and add the template to `Stenographer`.
- **roosterapp:** reword the comment at 75-77 to name frameworks that are not integration modules (for example `ADHSharedRuntime`, `OrderedCollections`, `KeyboardShortcuts`, which it already lists). No build change.
- **adh-daemon:** delete 683-690 and drop "Integrations (which loads Mail)" from the comment at 676-678; add the template to `TestClient Config`.
- **monitr:** delete 88 and add the template to `Monitr`.

A parent's nested copy of roosterapp or adh-daemon keeps its old pointer; `find_consumers.py` does not scan `external/`, and the next routine submodule advance picks the change up.

### 7. adhintegrations

- `tools/xcgen.py`: `--adhsdk-root PATH`, as in section 2. Without it, behaviour is unchanged.
- The hub-api diff result goes into the notes (section "What exists today"). No code changes.

### 8. What Phase 6 cannot remove

`AgenticDeveloperHubSDKMacOS` keeps linking `AgenticDeveloperHubSDKIntegrations` until Phase 8, so every macOS app that links `AgenticDeveloperHubSDKMacOS` still loads adhsdk's copy, through the transitive embed step. Phase 6 removes every entry a consumer names; the checklist goal's "none links an integrations target in adhsdk" holds for direct links, and Phase 8 removes the rest.

## Tiers

No new tiers and no new shared files.

- temporaltoolkit: everything is in the `apple-temporal-desktop` tier (`.abstractr.json:55-59`). Its `holds` text changes from "Mail, MacOS and Integrations frameworks" to name adhintegrations' Mail, Gmail and GmailUI, reached through the app's `external/adhintegrations`.
- olyloapp: `OlyloTools`'s `holds` text (`.abstractr.json:21`), as in Design section 5.
- temporalapp: the new test files go beside existing tests (`App/Tests`, `tools/`). Test files are never blocked.
- adhintegrations: `tools/xcgen.py` is an existing file.

Run `abstractr check <file>` on every changed source file, and `--new` on new ones.

## Recipes

- temporaltoolkit: `cookbook/desktop/apps/email/email-app/platform-notes.md:5` says the iOS screens are in `EmailTouchViewControllers.swift`. After the delete they are adhintegrations' `ADHIntegrationsGmailUI` views. Change it through `cookr`.
- temporalapp: the six recipe files listed above name old modules. Change them through `cookr`.
- olyloapp has no `.cookr.json`. adkitchen's `.cookr.json` exists, but only `project.yml` changes, which no recipe names (grep of `cookbook/` for the old names finds nothing). stenographer, roosterapp, adh-daemon and monitr have no `.cookr.json`.
- adhintegrations: `tools/` is not a recipe root.

Every task runs `cookr status` where a `.cookr.json` exists.

## Versioning

No version is bumped by hand.

- adhintegrations: `proj wt merge` bumps `adhintegrations` once (`.versionr.json`).
- temporalapp: its rule is different. Its pre-commit hook bumps the revision of each product a commit touches (`.claude/CLAUDE.md` versionr block). That is the repo's own mechanism, not a hand bump.
- olyloapp and stenographer have a `.versionr.json`; `proj wt merge` bumps what it bumps.
- temporaltoolkit, adkitchen, roosterapp, adh-daemon and monitr have no `.versionr.json`.

## Tests

This phase writes tests and runs none (Phase 9 runs them). Builds do run.

- **adhintegrations `tools/xcgen_test.py`:**
  - `--adhsdk-root` naming a full checkout gives `ADHSDK_ROOT` relative to the project directory and never looks at the siblings;
  - `--adhsdk-root` naming a checkout that lacks a referenced path exits 2 and names the missing path;
  - a relative `--adhsdk-root` resolves against the current directory;
  - without the flag, the sibling rule is unchanged (the existing cases stay).
- **temporaltoolkit `Tests/TemporalDesktopAppsTests/`:**
  - `EmailAppTests.swift` imports `ADHIntegrationsGmailUI` and `ADHIntegrationsMail` in place of `AgenticDeveloperHubSDKMacOS` and Integrations, and the `is` checks name `ADHIntegrationsGmailUI.MailBrowserViewController` and `ADHIntegrationsGmailUI.IntegrationsSettingsPanel`;
  - a new `test_email_viewsComeFromADHIntegrations`: `String(reflecting: type(of: content))` starts with `ADHIntegrationsGmailUI.`, and so does the settings controller's;
  - `ScriptedMail.swift` imports `ADHIntegrationsMail`.
- **temporalapp:**
  - the test files in the scan (`DaemonMailClientTests`, `MyStuffLayoutTests`, `XPCPeerGateTests`, `SettingsViewControllerTests`) take the new imports;
  - a new `App/Tests/IntegrationsModuleTests.swift`: `String(reflecting: MailClient.self) == "ADHIntegrationsMail.MailClient"`, and the settings window's integrations panel is an `ADHIntegrationsGmailUI.IntegrationsSettingsPanel`;
  - a new `tools/adhintegrations/test_one_adhsdk.py` (unittest, run by the repo's `pytest.ini`): every `AgenticDeveloperHubSDK.xcodeproj` path in `apple/Temporal/project.yml` and `external/temporaltoolkit/packages/apple/TemporalDesktop/project.yml`, resolved from its own file, is under `external/adhsdk`; the ADHIntegrations reference in both resolves to `external/adhintegrations`; and `xcgen.resolve_adhsdk_root` (imported from the submodule by path) picks `external/adhsdk`. It skips with a reason when the submodules are not checked out;
  - `install_test.py`: `build_release()` runs adhintegrations' `xcgen.py` before `xcodegen generate`, with `run` patched.
- **olyloapp:**
  - `tools/tests/test_generate_projects.py`: the adhintegrations step is first, passes `--adhsdk-root external/agenticpersonatoolkit/external/adhsdk`, and the dry run prints three steps; a missing adhintegrations checkout is an error, like a missing toolkit;
  - `OlyloTools/Tests/OlyloToolsTests.swift` and `Fakes.swift` take the new imports, and one new test checks `String(reflecting: MailClient.self) == "ADHIntegrationsMail.MailClient"`.
- **The five link-only repos:** no new tests. Their checks are the build, where the transitive embed step fails when a loaded framework is missing, and `find_consumers.py`.
- **`find_consumers.py`:** unchanged and no new tests; its run is the proof.

## Proof

- adhintegrations: `python3 -m py_compile tools/xcgen.py tools/xcgen_test.py`; `python3 tools/xcgen.py` exits 0 and prints `ADHSDK_ROOT=../../../external/adhsdk`; `python3 tools/xcgen.py --adhsdk-root external/adhsdk` prints the same.
- temporaltoolkit: proven inside temporalapp's worktree (below). `python3 -m py_compile` has nothing to check.
- temporalapp, from the worktree:
  - `git submodule update --init external/adhsdk external/temporaltoolkit external/adhintegrations external/agenticdaemon external/roosterapp` (no `--recursive`);
  - `python3 external/adhintegrations/tools/xcgen.py` exits 0 and prints `ADHSDK_ROOT=../../../../adhsdk`;
  - `xcodegen generate` in `apple/Temporal`;
  - from `apple/`, `cc-xcbuild BuildAll` and `cc-xcbuild Temporal-iOS` (DerivedData `Temporal-<worktree>`);
  - `python3 -m py_compile install tools/adhintegrations/test_one_adhsdk.py` (the `install` script through `python3 -c "import ast,sys;ast.parse(open('install').read())"`).
- olyloapp: `python3 tools/generate_projects.py` exits 0; `cc-xcbuild OlyloTools`, `cc-xcbuild olylod` and `cc-xcbuild OlyloApp` from `apple/`.
- adkitchen: `python3 scripts/dev.py build` (its documented build script).
- stenographer, adh-daemon, monitr: `xcodegen generate` in the project directory, then `cc-xcbuild Stenographer`, `cc-xcbuild "TestClient Config"` and `cc-xcbuild Monitr`.
- roosterapp: comment only; `xcodegen generate` in `Apple/Rooster` must still succeed.
- Per branch: `python3 tools/find_consumers.py --root <worktree>` from adhintegrations. For each of the eight consumer worktrees, the report has no `old.swift` entry, and `mixed` is empty.
- The UI repoint, which the scanner cannot see: `grep -rlE "\b(MailBrowserViewController|MailBrowserModel|IntegrationsSettingsPanel)\b" --include='*.swift'` in temporalapp's and temporaltoolkit's worktrees lists only files that `import ADHIntegrationsGmailUI`.
- After every branch merges, `python3 tools/find_consumers.py` over `~/Development/projects`:
  - exits 0, and `mixed` is `[]`;
  - no consumer has an `old.swift` entry;
  - adh-daemon, adkitchen, roosterapp, stenographer and monitr no longer appear;
  - temporalapp and olyloapp appear with `new.swift` only, and temporaltoolkit with `new.swift` and `new.web`;
  - the web consumers' `old.web` entries are unchanged (Phase 7);
  - temporalapp's drift warning is gone (its adhsdk is `ad3655a3e`); the others' warnings remain.
- `abstractr check` is clean on every changed source file, and `cookr status` shows nothing new uncovered.

## Merge order

1. adhintegrations (Task 1). olyloapp pins it, and every other consumer may pin its main.
2. The five link-only repos, in any order, at any time.
3. temporaltoolkit (Task 2), then temporalapp (Task 3) right after it, with temporalapp's `external/temporaltoolkit` moved to temporaltoolkit main and `external/adhintegrations` to adhintegrations main before its merge. Until temporalapp merges, temporalapp main still pins the old temporaltoolkit, so nothing breaks in between. Both wait on Open question 1.
4. olyloapp (Task 4), with `external/adhintegrations` moved to adhintegrations main before its merge.
5. The final `find_consumers.py` run and the notes (Tasks 10-11) land on adhintegrations after the rest.

## Risks

- **Gmail stands down in temporalapp until Phase 8.** See "The stand-down guard". This is Open question 1.
- **temporalapp's adhsdk jumps 231 commits.** Moving temporaltoolkit forces `external/adhsdk` from `67e3c7089` to `ad3655a3e` (the sync test). Unrelated adhsdk changes may break the build. Such a break is fixed in temporalapp's branch and recorded in the notes. An adhsdk change it needs is reported, not made: adhsdk is read-only here.
- **Two copies loaded in one macOS process.** Until Phase 8, temporalapp's app and daemon load both adhsdk's Integrations/Mail and adhintegrations' Gmail/Mail. Swift types are distinct, so code compiles, but Objective-C class names exposed by both (for example `NSObject` subclasses without `@objc` names) can log "Class X is implemented in both" at launch. That is a log line, not a failure; the notes record any seen.
- **Transitive embedding replaces explicit embeds.** If adhsdk's embed script misses a framework, the build fails (it fails on a missing product), which the proof build shows. A tool target (temporald, temporal-cli) has no bundle; in Debug its frameworks sit beside it in the products directory, and `install`'s otool walk embeds them for Release.
- **Generated `ADHIntegrations.xcodeproj`.** It is ignored in adhintegrations, so a fresh temporalapp or olyloapp checkout must run xcgen before `xcodegen`. `install` and `generate_projects.py` do it; a hand `xcodegen` in `apple/Temporal` without it fails. temporalapp's README build steps say so.
- **SwiftPM package identity.** adhintegrations names its packages under `~/Library/Developer/SharedPackages`, as temporalapp and adhsdk do (`apple/Temporal/project.yml:37-47`). A consumer that names one by URL would hit duplicate-identity errors; none does today (grep `url:` in the touched `project.yml` files).
- **TemporalDesktop pbxproj regenerated outside its repo.** Generating it in temporalapp's submodule checkout and copying it back is only safe if XcodeGen writes no absolute paths. The diff is checked for `/Users/` before commit.

## Decisions taken as assumptions

- 💡 Phase 6: hub-api has nothing to sync. The diff shows only the Phase 3 import rewrites, and adhsdk has no commit on those paths since `5f0f2132a`. No drift-check script is added. A reversal adds a `tools/hub_api_drift.py` that normalises the two import lines and diffs.
- 💡 Phase 6: the link-only repos replace their explicit adhsdk Integrations/Mail embeds with adhsdk's `embed_transitive_frameworks.py` post-build step (the template roosterapp and olyloapp already use), rather than just deleting them, because `AgenticDeveloperHubSDKMacOS` still loads those frameworks and dyld would kill the app. temporalapp's app target does the same. A reversal restores the explicit entries and leaves them for Phase 8, which leaves `find_consumers.py` reporting them.
- 💡 Phase 6: only temporalapp and olyloapp gain `external/adhintegrations`. The link-only repos gain nothing, and temporaltoolkit reaches the app's checkout by a climbing path, like its adhsdk. A reversal adds the submodule to any repo that later imports a module.
- 💡 Phase 6: consumers do not initialise `external/adhintegrations/external/adhsdk`, and add no symlink and no `ignore = dirty`. A reversal adds Phase 5's symlink.
- 💡 Phase 6: `xcgen.py` gains `--adhsdk-root PATH` so olyloapp can point it at the persona toolkit's adhsdk. A reversal is a symlink `olyloapp/external/adhsdk` to that checkout, which xcgen's sibling rule would find. That changes the path Xcode sees, so it needs its own proof.
- 💡 Phase 6: olyloapp's adhintegrations is its own `external/adhintegrations`, not a submodule of agenticpersonatoolkit. A reversal moves it into the toolkit, which is a sixth repo to change.
- 💡 Phase 6: a name clash with `AgenticDeveloperHubSDKMacOS` is resolved by dropping that import where a file used it only for the integration views (temporaltoolkit's `EmailApp.swift`), and by qualifying with `ADHIntegrationsGmailUI.` elsewhere. A reversal qualifies everywhere and keeps the imports.
- 💡 Phase 6: `TemporalDesktopApps-macOS` and its tests drop their `AgenticDeveloperHubSDKMacOS` dependency, which only `EmailApp.swift` and `EmailAppTests.swift` used, and only for the two views. `ADHIntegrationsGmailUI-macOS` still depends on it. A reversal keeps the dependency line.
- 💡 Phase 6: temporalapp's `install` runs adhintegrations' `xcgen.py` before `xcodegen`, instead of documenting a manual step. A reversal removes one line and its test.
- 💡 Phase 6: `apple/Temporal.xcworkspace` is not changed; the projectReferences are enough to build. A reversal adds a `FileRef` for `ADHIntegrations.xcodeproj`.
- 💡 Phase 6: `TemporalDesktop.xcodeproj` is regenerated in temporalapp's worktree, where `external/temporaltoolkit` is checked out at the Phase 6 branch, and copied back to temporaltoolkit's worktree. A reversal stops committing the pbxproj in temporaltoolkit and generates it from temporalapp, which is a temporaltoolkit change of its own.
- 💡 Phase 6: parents that nest roosterapp or adh-daemon (temporalapp, adkitchen, stenographer) do not advance those pointers in this phase. A reversal adds a pointer bump to each parent's branch.
- 💡 Phase 6: roosterapp's change is a comment rewording only, since it links neither framework. A reversal leaves the comment and accepts two `find_consumers.py` hits.
- 💡 Phase 6: `find_consumers.py` is not taught the integration UI inside `AgenticDeveloperHubSDKMacOS`; a grep in the proof covers it. A reversal adds a type-name matcher to the scanner.
- 💡 Phase 6: the five link-only repos get no new tests; the build and `find_consumers.py` are their checks. A reversal adds a per-repo test that `project.yml` names no old module.

## Open questions

1. **Gmail in temporalapp until Phase 8.** After the move, `temporald` and the `Temporal` app load adhsdk's `AgenticDeveloperHubSDKIntegrations` through `AgenticDeveloperHubSDKMacOS` (`project.yml:259`; temporalapp `apple/Temporal/project.yml:265, 476`), so `ADHIntegrationsGmail`'s guard refuses the Gmail scheduler and every Gmail request (`AdhsdkIntegrationsCopy.swift:5-20`, `MailIntegrationService.swift:330`, `GmailRESTClient.swift:160`). Gmail sync and Gmail reading stop in Temporal from the temporalapp merge until Phase 8. Hub mail keeps working. Is that regression acceptable, or should Phase 8's adhsdk change (drop `AgenticDeveloperHubSDKMacOS`'s link at `project.yml:259` and delete `macOS/Features/Integrations/`) move into Phase 6, as an adhsdk branch merged with temporalapp? **Blocks:** merging Tasks 2 and 3 (temporaltoolkit and temporalapp). Their branches, builds and tests can be done first.
