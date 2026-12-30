# Dungeon Master Class — community reference book (byte-fidelity)

**Role: committed reference corpus.** This is a community-authored campaign the
developer downloaded and installed (2026-12-29, lessons L46). It is NOT a book this
repo authors, distributes, or repairs — it is **evidence**: its fields, spellings,
and error patterns ground the docs (`docs/quickref/*`, `docs/internals/`) and the
`tools/bookmodel` vocabularies.

- **Byte-fidelity policy**: never edit, "fix", or regenerate content here. Its
  `validate_book` findings are the expected mirror of the editor's Problems panel,
  not defects to clear. If the book is opened/saved in the editor on the instance,
  absorb the save wholesale (two-way sync, AGENTS.md) and update the counts below.
- **Attribution / removal**: community-authored; the original author is not recorded
  in this repo. If the author requests removal, drop the folder. Not covered by this
  repo's vendor attribution (NOTICE.md) beyond the fan-content posture.

## Book facts (spec-time)

- 1 campaign, ~4,700-line campaign.yaml, 19 steps / 18 user levels (all 40×40).
- `validate_book` at spec time: **756 errors / 89 warnings** — expected. The error
  families mirror the editor panel (unresolved else, unnamed events, missing piece
  declarations, footprint rows, truncated digit rows — see lessons L46).

## What this book evidences (docs citations)

- campaign.yaml: `illustration:`, step `music:`/`ambience:`, `mapRot:`,
  markerKinds `dungeon`/`sideQuest`, `icon_*` marker icons, flag scope `Scenario`,
  spawn-entry `id:` (named instances), piece `nameNumber:`, negative
  `damageModifiers` multipliers, `exitCriterion` values (`noEnemiesNear`,
  `keyAndNoEnemiesNear`), shop steps (`shop.slots` class/potion/general).
- encounters: `on custom(round: N)` trigger ×6, `tileEntered(..., marker: None)`.
- levels: terrain corner-grid heightfield (incl. lossless unquoted digit rows),
  prefab kinds `ladder`/`stairs`, ground textures (`stone_ground_moss_aitw`).
- engine pieces: `1x1Exit`, `RatsNest`, `PotionRack`, `MimicActive`, `PileOfBones_*`,
  `Kobold*`, element props, and more (see `tools/bookmodel/engine_vocab.py`).
