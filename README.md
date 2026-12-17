# adhintegrations

adhintegrations is the integrations tier of the adh stack, between adhsdk
underneath and adhfeatures above. It defines what an integration is, in Swift
(`ADHIntegrationsCore`) and TypeScript (`@adh-integrations/core`): a provider,
how it connects, where it syncs, its UI and what a model can do with it. It also
carries a checked-in copy of adhbackend's provider catalog, and the integration
modules (Gmail, mail, hub mail, the integrations pane) that moved here from adhsdk
in the adh-split. Start with [AGENTS.md](AGENTS.md) for the
layout, build commands and conventions.
