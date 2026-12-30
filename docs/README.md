# File-structure reference — index (progressive disclosure)

Layers, non-strict: **quickref** (what exists) → **constructs** (how a few load-bearing constructs behave) → **internals** (what the engine's delivered data told us). Every claim carries an evidence tier: **corpus** (validated campaign files read directly), **metadata** (IL2CPP metadata/asset-catalog string analysis), **log** (game log observation), **online** (web-corroborated).

Per-machine facts (paths on your machine) are documented in [deployment.md](deployment.md) and resolved at use time — never hardcoded anywhere in this repo.

- [quickref/campaign-yaml.md](quickref/campaign-yaml.md) — manifest schema + scenario/step schema
- [quickref/encounters-dsl.md](quickref/encounters-dsl.md) — triggers, statements, conditions
- Tooling: `tools/bookmodel/*` (typed models for campaign/.enc/.lvl) + `tools/validate_book.py`
  (whole-book validator; loader-parity + loader-invisible play-path risks)
- [quickref/debug-tools.md](quickref/debug-tools.md) — launch flags (`-logfile` overwrite semantics),
  `feature_toggles.txt` dev toggles, the in-game debug/console surface (F2 + `FIDELITY_DEBUG`)
- [constructs/](constructs/) — popup, flags, spawnPiece, quests, control flow
- [internals/engine-surface.md](internals/engine-surface.md) — behavior ceilings, catalogs, evidence tiers
- [research/](research/) — dated research cards (one-off investigative questions; online evidence)
- [deployment.md](deployment.md) — per-machine locations, deploy/verify, validation behaviors
- [open-questions.md](open-questions.md) — tracked unknowns
