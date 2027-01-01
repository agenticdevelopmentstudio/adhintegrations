
- **Layout**: A two-level rail (Destinations, then Integrations) with the detail beside it; the detail is a stack of cards (provider info, Configuration, optional webhook, "What this does", connected accounts, synced data).
- **Dialogs**: The picker has a fixed `h-[32rem]` frame so filtering does not resize it. Dialogs take a host `dialogSurfaceClassName` because they portal to the document body.
- **Colour and type**: The source uses the host's design tokens (`apt-text`, `apt-text-muted`) and sdk components; it sets no colours of its own beyond green for an ok test and red for errors and warnings. It does not state sizes, radii or shadows.
- **Styling**: Tailwind classes, generated through `sources.css`; `class-variance-authority` and lucide icons are dependencies.

