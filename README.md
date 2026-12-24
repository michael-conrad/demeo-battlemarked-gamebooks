# demeo-battlemarked-gamebooks

Unofficial community **game books** — complete custom campaigns — for the tabletop video game **Demeo x Dungeons & Dragons: Battlemarked** (developer: Resolution Games), including file-format documentation and small authoring/verification tools. Everything here is fan-made, agent-assisted text: campaign `.yaml` + `.enc` files written and version-controlled directly, playable through the game's official Campaign Editor.

> **Unofficial.** demeo-battlemarked-gamebooks is unofficial Fan Content permitted under the Fan Content Policy. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. (c)Wizards of the Coast LLC.
>
> Not affiliated with or endorsed by Resolution Games AB. Demeo is a trademark of Resolution Games AB. Dungeons & Dragons is a trademark of Wizards of the Coast LLC (and affiliates).

## What a "book" is

A book is one folder under `books/` that mirrors the game's custom-campaign folder layout exactly (`campaign.yaml` + `encounters/` + any level files the editor produces). A book folder is both the unit of source control here and the unit of distribution into the game — copy one into the game's Campaigns directory and it is playable. See the official editor announcement for the authoring environment: the Campaign Editor Beta, https://www.battlemarked.com/blog/campaign-editor-beta

## Using the books

1. Deploy a book into the game's campaign folder with `tools/deploy_books.py` (or copy the folder yourself).
2. Reload the game's menu; use `tools/verify_campaigns.py` to read the game's load results from its log.
3. Play. The editor is the in-game GUI for patching; this repo is the source of truth and deploys overwrite instances.

## Layout

- `books/` — one folder per complete game book.
- `docs/` — file-structure reference (progressive disclosure: quickref, constructs, internals, deployment).
- `lessons-learned/` — per-session correction catalogs that feed the docs and tools.
- `roadmap/` — capability / books / ecosystem-watch tracks.
- `tools/` — deploy, verify, and book-reference linting.

Full disclaimers and attribution: `NOTICE.md`. This project is non-commercial; the Wizards Fan Content Policy (https://company.wizards.com/en/legal/fancontentpolicy) governs the D&D-related content here.
