# [SPEC] Two-way books↔instance sync + incorporate the additional-campaign corpus into docs/tooling

## 1. Intent and Executive Summary

**Problem Statement.** Two gaps opened by the 2026-12-24/29 sessions. (a) **Sync**: the
game's editor has become the developer's authoring surface — instance-side editor
saves carry work the repo does not know about (user-built levels, editor-wired
scenes, editor-flipped step settings, ground painting), while the repo's standing
posture is one-way deploy (spec #1). Instance-side work is lost on the next deploy,
and repo-side edits are lost if an editor save is absorbed naively — exactly the
loss class the developer's original directive ("the git and live game subfolders
need to kept in sync for the git to be of any use") warned about. (b) **Corpus**:
the campaigns added this session — community reference books `Dungeon_Master_Class`
and `Ruine_Drachenstein_German` (byte-fidelity downloads), plus this repo's generated
book (`Galath_Gallahads_Adventures`) and disposable probes (`KitProbe_1`,
`TerrainProbe_1`, `ShapeProbe_1`) — decode schema surface the docs do not cover
(terrain heightfields, `groundLayers`, floors-height semantics, `wallKitsAbove`,
shop steps, per-spawn `id:`/`custom:` overrides, new trigger spellings and limits),
and the docs' evidence tiers do not distinguish committed reference corpus from our
own generated artifacts.

**Root Cause / Motivation.** Spec #1 chose one-way deploy because the editor was
then a verification surface; that premise no longer holds (lessons L40: "instance =
the user's authoring surface"). The reference docs were written against the early
corpus (×1..×4); the new decode lives only in `lessons-learned/` and
`tools/bookmodel/*`, unreachable to a reader building campaigns. An earlier review
attempt additionally mislabeled our generated book as a reference and cited absent
corpus (Greek etc.) as if present — provenance must be honest for the docs to be
trustworthy.

**Approach Chosen.** (1) Standing two-way sync rule in `AGENTS.md` + a sync
procedure section in `docs/deployment.md` (absorb → repair → validate → deploy
back; repo stays authoritative; nothing is ever auto-deleted). (2) Docs
incorporation: the quickrefs and constructs pages updated with every
field/layer/trigger/limit newly proven, each carrying its evidence class.
(3) `tools/bookmodel/engine_vocab.py` catalogs extended from the committed
reference corpus only. (4) Example hygiene: provenance READMEs for the reference
books (source, byte-fidelity policy, expected linter counts), the generated book's
README re-synced to the shipped book, a probe description corrected, the books
roadmap registered.

**Alternatives Considered & Why Discarded.**
- Keep one-way deploy: rejected by the developer's directive ("need to be kept in
  sync so that things don't get lost") — one-way loses instance-side editor work.
- Mount the repo at the game's Campaigns folder (worktree/symlink): rejected in
  spec #1 (Steam-prefix colocation risk) and again here — absorption is occasional,
  not continuous; the symlink bridge in `docs/deployment.md` already covers viewing.
- Sync daemon/automation: premature — sync events are session-gated (deploy after
  repo edits, absorb after editor saves); tools exist for both directions.
- "Repair" the community reference books so the linter goes green: rejected — they
  are byte-fidelity evidence; repairing destroys the evidence and misreports the
  editor-panel mirror (lessons L46).

**Key Design Decisions.**
- **Evidence classes** (strict ordering): committed-corpus (DMC/Ruine,
  byte-fidelity) > loader-log strings > metadata strings > probe-observed (our
  books — exercise tolerance only, never semantics) > session-read-absent
  (Greek, Dragon_Castle_2, Dooleys, Fort_Babris — citable only with the absent
  caveat, never as in-repo corpus).
- **Two-way sync contract**: repo → instance = `tools/deploy_books.py` (overwrites
  tracked books only, never deletes); instance → repo = wholesale absorption of
  editor saves (the editor re-serializes: CRLF, revision/guid churn, `.enc`
  re-splits, digit-only grid rows YAML-parsed as truncated ints), then repair
  (E14 census), re-apply repo edits, `tools/validate_book.py`, deploy back.
  `tools/verify_campaigns.py` reads the game's own load verdict.
- **Reference books are not repair targets**: their `validate_book` error counts
  (DMC 756/119, Ruine 121/21 at spec time) are expected and documented per book.
- **Catalog policy unchanged**: unknown → warn, never hard-fail; additions land
  only from the committed corpus or loader strings; our own books' values get
  probe-only provenance labels where they appear at all.

**User Intent / Original Prompt.** Developer directives, verbatim and dated:
- 2026-12-30: "update root AGENTS.md the books and the live game's custom campaign
  folders need to be kept in sync so that things don't get lost."
- 2026-12-30: "create a spec for this and for incorporating all new information
  gleaned from the additional campaigns. then implement for PR."
- 2026-12-30 (process constraints): "you used the forbidden question tool and
  attempted to pidgeon-hold the dev" — no preset-choice prompting, no question
  tool; "Galath is your generated campaign, it is not a suitable reference";
  "why isn't the greek campaign in the list?" — absent corpus must be
  provenance-honest; "it is mandatory to load matching skill cards for work flows
  before starting said workflows."

## 2. Not Included

- Repairing DMC/Ruine content — byte-fidelity reference; see R-13.
- Adding Greek / Dragon_Castle_2 / Dooleys / Fort_Babris to the repo — the sources
  are not in-repo; developer-supplied only.
- CI pipelines, hosted runners, or sync automation beyond the documented procedure
  and the existing deploy/verify tools.
- License adjudication for the community books beyond honest provenance notes in
  their READMEs (community-authored; removal-on-request posture).
- Edits to the generated book's content beyond its README and probe-description
  metadata (it is our artifact, not corpus).

## 3. Requirements

- **R-1 (sync rule)**: `AGENTS.md` SHALL carry the standing two-way sync rule —
  repo ↔ live Campaigns folder — covering both directions (deploy vs
  absorb→repair→validate→deploy-back), `verify_campaigns.py` as the load verdict,
  and the never-hand-type-book-paths rule (glob).
- **R-2 (sync procedure)**: `docs/deployment.md` SHALL document the sync procedure
  including the editor's re-serialization hazards (CRLF contract, revision/guid
  churn, `.enc` re-split, digit-only grid rows as truncated YAML ints) and the
  repair/validate/deploy cycle.
- **R-3 (provenance)**: docs SHALL mark evidence as committed-corpus vs
  probe-observed vs session-read-absent; the generated book and probes MUST NOT be
  cited as reference evidence; DMC and Ruine SHALL carry provenance READMEs naming
  their source, the byte-fidelity policy, and their expected linter counts.
- **R-4 (campaign-yaml quickref)**: add fields observed in the committed corpus —
  top-level `illustration:`; step `music:`/`ambience:`; shop-step `shop.slots`
  schema; spawn-entry `id:` and `custom:` per-instance overrides; piece
  `nameNumber:`; scenario `mapRot:`; markerKinds `dungeon`/`sideQuest` and `icon_*`
  marker icons; flag scope `Scenario`; enemyLists tier keys lowercase
  (`veryCommon/common/uncommon/rare`) + `amount`; `exitCriterion` values
  (`noEnemiesNear`, `keyAndNoEnemiesNear`); negative damage-multiplier values;
  `level: custom/<SceneName>` marked proven (drop the "wiring under test" comment).
- **R-5 (levels-lvl quickref)**: add the terrain corner-grid heightfield format and
  its int-row hazard; `floors` digit semantics (wall-cell height in storeys,
  open-cell roof/floor plate, blank = fence-height); wall-glyph height trichotomy
  (0/1/2 = Full/Half/Open); `wallKitsAbove` storey layers; `groundLayers` ground
  painting; `marks` grid; prefab kinds `ladder`/`stairs`; the E14 digit-row
  re-serialization hazards; sizes with provenance (DMC proves 40×40; our
  16–32×32/20×14/24×18/30×22 are probe/generated, labeled as such).
- **R-6 (encounters-dsl quickref)**: record `on custom(round: N)` as exercised
  (DMC ×6; spelling + round arg; semantics unproven) and the `tileEntered(…,
  marker: …)` argument (DMC; observed with `None`).
- **R-7 (constructs doc)**: add the popup page 350-character limit, the loader's
  "popup has no end entries" structural rule, the else-after-option legality
  nuance (loader-legal, editor-orphaned), the shop-step schema, and per-spawn
  `id:`/`custom:` override grammar.
- **R-8 (open-questions)**: strike the answered items — terrain heightfield decode,
  groundLayers grammar, wall-glyph alphabet (trichotomy), custom-trigger spelling,
  shop-step schema, step→scene wiring — keeping the placement-frame question and
  the remaining semantic gaps open.
- **R-9 (engine-surface)**: correct the aiBehaviour enum spellings (`GlassCannon`,
  `MoveTowardsPositions`); mark `Skittish` as probe-only (our book exercises it;
  no committed-corpus proof); retract the "custom-level landing location is an
  open question" line (answered: `levels/<Name>.lvl` + `scenes:`).
- **R-10 (docs index)**: `docs/README.md` SHALL index the generators
  (`gen_galath_city`, `galath_layout`, `build_galath_campaign`, `gen_kitprobe`),
  `verify_campaigns.py`, the sync rule, and the reference-book provenance policy.
- **R-11 (engine_vocab)**: extend catalogs from the committed corpus only —
  `TRIGGERS["custom"]` → (`round`,), `tileEntered` → + `marker`; `MARKER_KINDS` +
  `sideQuest`, `dungeon`; flag scopes + `Scenario`; marker-icon prefixes
  `MapMarkersIcon_`/`icon_`; prefab kinds + `ladder`, `stairs`; ground textures +
  `stone_ground_moss_aitw`, `snow_dirty_01`. No generated-book-only values enter
  as proven.
- **R-12 (example hygiene)**: the Galath README SHALL match the shipped book
  (dev-32 board, one scenario, 9 steps, shops on shipped `LevelDefinition_*` scenes,
  custom interiors unreferenced); the TerrainProbe description SHALL match its
  contents (2 levels); `roadmap/books.yaml` SHALL register the reference corpus
  and the probe books and correct the stale Galath description.
- **R-13 (negation)**: MUST NOT repair the community books, MUST NOT add absent
  corpus files, MUST NOT cite generated/probe books as reference evidence, MUST
  NOT use the question tool or preset-choice prompting (developer constraint).

## 4. Success criteria

| ID | Criterion | Class | Instrument |
|----|-----------|-------|------------|
| SC-1 | AGENTS.md carries the two-way sync rule with both directions, the hazards, and the glob rule | structural | Content read against R-1 |
| SC-2 | deployment.md documents the absorb→repair→validate→deploy-back procedure and the editor re-serialization hazards | structural | Content read against R-2 |
| SC-3 | No doc cites the generated book or probes as evidence of engine behavior; provenance classes appear where the reference books are cited | structural | Grep sweep of docs/ + books READMEs for "proven by Galath"/probe-as-evidence phrasing — absence check |
| SC-4 | campaign-yaml quickref enumerates the R-4 field set with the lowercase enemyLists tiers | structural | Content read against R-4 |
| SC-5 | levels-lvl quickref covers terrain, groundLayers, floors semantics, wallKitsAbove, marks, E14 hazards, ladder/stairs kinds, provenance-labeled sizes | structural | Content read against R-5 |
| SC-6 | encounters-dsl quickref records custom(round:) exercised + tileEntered marker arg | structural | Content read against R-6 |
| SC-7 | constructs doc covers popup 350 limit, no-end-entries rule, else nuance, shop steps, spawn id:/custom: | structural | Content read against R-7 |
| SC-8 | open-questions strikes the answered set, keeps the placement-frame gap | structural | Content read against R-8 |
| SC-9 | engine-surface spells GlassCannon/MoveTowardsPositions, marks Skittish probe-only, retracts the custom-level-landing open question | structural | Content read against R-9 |
| SC-10 | docs/README indexes generators, verify tool, sync rule, provenance policy | structural | Content read against R-10 |
| SC-11 | validate_book on DMC/Ruine: the targeted warning classes (markerKind, flag scope, prefab kind, marker icon, ground texture) drop to zero; totals otherwise unchanged; Galath/probes stay 0 errors | behavioral | `python3 tools/validate_book.py` run before/after, output diff on the named classes |
| SC-12 | DMC and Ruine provenance READMEs present with source, byte-fidelity policy, expected linter counts | structural | File presence + content read |
| SC-13 | Galath README structure matches its campaign.yaml (dev-32, 1 scenario, shipped-scene shops) | structural | Content read cross-checked against the book's campaign.yaml |
| SC-14 | TerrainProbe description reflects 2 levels | structural | Content read |
| SC-15 | roadmap/books.yaml registers reference corpus + probes, Galath description corrected | structural | YAML parse + content read |
| SC-16 | Store record 7 exists with spec+plan artifacts on issues-data; record 1's one-way posture carries the operative-truth amendment | structural | Branch content read of issues-data |

## 5. Dependencies

| Reference | Relationship | Status |
|-----------|--------------|--------|
| Staged changeset (books corpus, probes, bookmodel tooling, session docs) | Implementation base — this spec's docs/catalog edits apply on top | present (staged, uncommitted at spec time) |
| lessons-learned/session-2026-12-24/README.md (L4–L46) | Grounds every decode this spec promotes into docs | satisfied |
| Spec #1 (record 1) | Superseded one-way posture — amendment appended | satisfied |
| Spec #3 (record 3) | Store/CLI conventions (gh for store mutations; amendment style) | satisfied |
| Live game instance (this machine) | Grounds the sync procedure's hazards (editor saves, Player.log) | satisfied |

## 6. Traceability

| Requirement | Success criteria |
|-------------|------------------|
| R-1 | SC-1 |
| R-2 | SC-2 |
| R-3 | SC-3, SC-12 |
| R-4 | SC-4 |
| R-5 | SC-5 |
| R-6 | SC-6 |
| R-7 | SC-7 |
| R-8 | SC-8 |
| R-9 | SC-9 |
| R-10 | SC-10 |
| R-11 | SC-11 |
| R-12 | SC-13, SC-14, SC-15 |
| R-13 | SC-3, SC-11, SC-16 |

## 7. Documentation Sources

| Source | Type | Location | Verification |
|--------|------|----------|--------------|
| Dungeon_Master_Class | committed corpus | books/Dungeon_Master_Class/ (campaign.yaml + encounters + levels) | Read this session; fields cited in R-4/R-6 verified by grep |
| Ruine_Drachenstein_German | committed corpus | books/Ruine_Drachenstein_German/ | Read this session; enemyLists tiers, spawn custom:, shop slots verified by grep |
| lessons catalog | session record | lessons-learned/session-2026-12-24/README.md | Read; L20/L21 (terrain/groundLayers), L22 (glyphs), L33 (E14), L40 (absorb workflow), L46 (corpus entry) |
| bookmodel sources | code | tools/bookmodel/{campaign,lvl,enc}.py + engine_vocab.py | Read; catalog constants and warn sites enumerated for R-11 |
| Player.log observations | log | live instance (this machine) | Prior sessions (loader strings, size limits) — cited, not re-run |

## 8. Cost Frame

- All SCs are structural content checks or one `validate_book` run; the only
  behavioral instrument (SC-11) costs one local execution.
- Skipping the sync rule risks losing instance-side editor work (the loss class the
  developer's directive exists to prevent); skipping provenance honesty risks docs
  that teach authors from generated artifacts as if they were engine ground truth.

## 9. Edge Cases

- **Condition**: an editor save lands while the repo has uncommitted edits to the
  same book. **Expected**: absorb wholesale, then re-apply repo edits on the
  absorbed base (never merge-by-handle); repair E14 rows; validate; deploy.
  **Resolution**: R-1/R-2.
- **Condition**: the reference books' linter counts change after a future editor
  open/save on the instance. **Expected**: counts in the provenance READMEs are
  spec-time values; a future re-absorb updates them (the books remain byte-fidelity
  to whatever the instance holds). **Resolution**: R-3 note.
- **Condition**: a catalog entry appears in our generated book only.
  **Expected**: no vocab entry; the linter keeps warning — provenance label
  "probe-only" in docs, never "proven". **Resolution**: R-11/R-13.
- **Condition**: the editor panel disagrees with the linter. **Expected**: panel
  wins; mirror the new rule as an E-rule per the standing discipline.
  **Resolution**: lessons convention (not re-specified here).

## 10. Completion gate

Every SC passes before this spec closes; the PR carries the evidence transcripts
(validate_book before/after, content checks) in its body; store artifacts land on
`issues-data` with the record-1 amendment appended.
