# Ruine Drachenstein (German) — community reference book (byte-fidelity)

**Role: committed reference corpus.** A community-authored German-language campaign
the developer downloaded and installed (2026-12-29, lessons L46). Not authored or
repaired by this repo — it is **evidence**, byte-fidelity:

- **Byte-fidelity policy**: never edit or "fix" content here. Its `validate_book`
  findings are the expected mirror of the editor's Problems panel. Editor saves on
  the instance get absorbed wholesale (two-way sync, AGENTS.md); update the counts
  below if they change.
- **Attribution / removal**: community-authored; original author not recorded here.
  Removal-on-request. Fan-content posture per NOTICE.md.

## Book facts (spec-time)

- `language: de` — the corpus proof that prose localizes while ids stay ASCII.
- 1 campaign, 5 steps, 4 user levels (all 40×40: Dragon_Castle, Dungeon, Wald,
  Level_1).
- `validate_book` at spec time (2026-12-29): **121 errors / 21 warnings** — expected.
  After the 2027-01-01 reference update: **116 errors / 13 notes** — still expected
  (byte-fidelity; the mirror of the community author's Problems panel).

## What this book evidences (docs citations)

- `enemyLists` with **lowercase tier keys** `veryCommon/common/uncommon/rare` +
  `amount`; `autoSpawns: {enabled, enemyList}`; `exitCriterion` values.
- Spawn-entry **`custom:` per-instance overrides** (`visualScale`, `hp`, `attack`,
  `movementRange`, `overrideStatusEffects`, `spawnWith: [Regeneration]`).
- Shop steps (`shop.slots`), engine pieces `1x1Exit` and `RatsNest`, prefab kinds
  `ladder`/`stairs`, ground texture `snow_dirty_01`.
