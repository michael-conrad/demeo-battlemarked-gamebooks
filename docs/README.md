# File-structure reference — index (progressive disclosure)

Layers, non-strict: **quickref** (what exists) → **constructs** (how a few load-bearing constructs behave) → **internals** (what the engine's delivered data told us). Every claim carries an evidence tier: **corpus** (validated campaign files read directly), **metadata** (IL2CPP metadata/asset-catalog string analysis), **log** (game log observation), **online** (web-corroborated).

Corpus provenance classes: **committed reference books** (Dungeon_Master_Class, Ruine_Drachenstein_German — byte-fidelity; see their READMEs) are evidence; this repo's **generated book and probes are probe-only** (exercise tolerance, never semantics); **session-read-absent** books (Greek, Dragon_Castle_2, Dooleys, Fort_Babris) are cited in lessons only, never as in-repo corpus.

Per-machine facts (paths on your machine) are documented in [deployment.md](deployment.md) and resolved at use time — never hardcoded anywhere in this repo.

- [quickref/campaign-yaml.md](quickref/campaign-yaml.md) — manifest schema + scenario/step schema
- [quickref/encounters-dsl.md](quickref/encounters-dsl.md) — triggers, statements, conditions
- [quickref/levels-lvl.md](quickref/levels-lvl.md) — user-built levels: format, terrain/groundLayers/floors layers, editor round-trip hazards
- Tooling: `tools/bookmodel/*` (typed models for campaign/.enc/.lvl) + `tools/validate_book.py`
  (whole-book validator; loader-parity + loader-invisible play-path risks) +
  `tools/verify_campaigns.py` (game log load verdicts)
- Book generators (this repo's books only): `tools/gen_galath_city.py`,
  `tools/galath_layout.py`, `tools/build_galath_campaign.py`, `tools/gen_kitprobe.py`
- [quickref/debug-tools.md](quickref/debug-tools.md) — launch flags (`-logfile` overwrite semantics),
  `feature_toggles.txt` dev toggles, the in-game debug/console surface (F2 + `FIDELITY_DEBUG`)
- [constructs/](constructs/) — popup (limits, else rules), flags, spawnPiece, quests, shop steps
- [internals/engine-surface.md](internals/engine-surface.md) — behavior ceilings, catalogs, evidence tiers
- [research/](research/) — dated research cards (one-off investigative questions; online evidence)
- [deployment.md](deployment.md) — per-machine locations, deploy/verify, the two-way sync procedure
  (absorb → repair → validate → deploy back; AGENTS.md standing rule)
- [open-questions.md](open-questions.md) — tracked unknowns
