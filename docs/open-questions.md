# Open questions (tracked; seed = the full-vocabulary card's gaps list, growing as evidence lands)

- ~~onCustom trigger: DSL spelling and args~~ — **spelling answered**: `on custom(round: N)` exercised ×6 in Dungeon_Master_Class; the trigger's semantics beyond its args remain unproven (see quickref/encounters-dsl.md). [DMC corpus]
- hero-piece fields (customClass, loot) in user campaigns
- ~~where GUI-built custom levels land as files~~ — **answered**: `levels/<Name>.lvl` + `scenes:` manifest block (see quickref/levels-lvl.md).
- gameOver trigger reachability from the DSL
- overrideStats/overrideCards true-semantics (editor panels expose more piece stats than sample campaigns carried)
- AiBehaviourDetails parameter exposure in the editor
- EncounterTriggerId member list vs the editor TriggerTypes naming deltas
- ~~horizontal scene size limits~~ — **answered**: scenes enforced to **3..128** per axis; storeys 0..8, wall height Full/Half/Open. [log]
- ~~step → scene wiring~~ — **answered**: `level: custom/<SceneName>` (see quickref/levels-lvl.md). [corpus + log]
- ~~.lvl wall glyph alphabet~~ — **answered (height classes)**: digit glyphs 0/1/2 = Full/Half/Open; alpha glyphs are kit styles ('a' hedge). Kit-relative style mapping beyond the decoded samples stays open. [community corpus]
- ~~.lvl terrain layer~~ — **answered**: corner-grid heightfield — 2·sizeY+1 rows × 2·(2·sizeX+1) chars, two-char base-20 pairs per corner, '..' = flat (see quickref/levels-lvl.md). [community corpus + loader strings]
- ~~ground painting~~ — **answered**: `groundLayers` [{rows, texture}] texture masks, editor-proven (see quickref/levels-lvl.md).
- ~~shop steps~~ — **answered**: `type: shop` + `shop.slots` (see quickref/campaign-yaml.md). [DMC + Ruine]
- placement coordinate frame (bottom-indexed single-sample decode; needs a second editor-placed save to confirm)
- aiBehaviour value `Skittish`: the class exists in metadata, but it is exercised only by this repo's generated book (probe-only) — no committed-corpus proof.
