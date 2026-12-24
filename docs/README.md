# File-structure reference — index (progressive disclosure)

Layers, non-strict: **quickref** (what exists) → **constructs** (how a few load-bearing constructs behave) → **internals** (what the engine's delivered data told us). Every claim carries an evidence tier: **corpus** (validated campaign files read directly), **metadata** (IL2CPP metadata/asset-catalog string analysis), **log** (game log observation), **online** (web-corroborated).

Per-machine facts (paths on your machine) are documented in [deployment.md](deployment.md) and resolved at use time — never hardcoded anywhere in this repo.

- [quickref/campaign-yaml.md](quickref/campaign-yaml.md) — manifest schema + scenario/step schema
- [quickref/encounters-dsl.md](quickref/encounters-dsl.md) — triggers, statements, conditions
- [constructs/](constructs/) — popup, flags, spawnPiece, quests, control flow
- [internals/engine-surface.md](internals/engine-surface.md) — behavior ceilings, catalogs, evidence tiers
- [deployment.md](deployment.md) — per-machine locations, deploy/verify, validation behaviors
- [open-questions.md](open-questions.md) — tracked unknowns
