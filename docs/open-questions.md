# Open questions (tracked; seed = the full-vocabulary card's gaps list, growing as evidence lands)

- onCustom trigger: DSL spelling and args (unexercised in every corpus read)
- hero-piece fields (customClass, loot) in user campaigns
- ~~where GUI-built custom levels land as files~~ — **answered**: `levels/<Name>.lvl` + `scenes:` manifest block (see quickref/levels-lvl.md). New sub-questions: step→scene wiring field (name-based `level:` candidate being tested); wall glyph alphabet per kit; placement coordinate frame (bottom-indexed per single-sample decode).
- gameOver trigger reachability from the DSL
- overrideStats/overrideCards true-semantics (editor panels expose more piece stats than sample campaigns carried)
- AiBehaviourDetails parameter exposure in the editor
- EncounterTriggerId member list vs the editor TriggerTypes naming deltas
- ~~horizontal scene size limits~~ — **answered**: scenes enforced to **3..128** per axis (log message interpolates the constants on an oversized probe); storeys 0..8, wall height Full/Half/Open. [log]
- **Step → scene wiring — answered (`level: custom/<SceneName>`; see quickref/levels-lvl.md).**
- .lvl wall glyph alphabet per kit (only one building line observed; glyphs are kit-relative) and placements bottom-indexed frame (single-sample decode, need a second editor-placed save)
