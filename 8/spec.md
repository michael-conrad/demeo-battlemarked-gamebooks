# [SPEC] Galath town fix pass — shopfront merchants, gate-gap geometry, book docs re-sync

## 1. Intent and Executive Summary

**Problem Statement.** Full analysis of the Galath town board (dev-32,
`books/Galath_Gallahads_Adventures/levels/GalathCrossing.lvl` + campaign wiring,
2026-12-30 session) against the developer goal — "actual constructs that represent
buildings with merchants that can be interacted with in the front of each shop" —
found the town is structurally sound (four sealed shop compounds with real
wall-ring + raised-roof house constructs) but (a) **every shopfront merchant is
absent from the board**: `piece_5` Marla, `piece_6` Vellum and `piece_11` Brakka
(plus `piece_8` Yara, flavour) carry fully authored, loader-valid buy/interact
encounters (`encounters/pieces/piece_5..11.enc`, proven `removeGold → giveCard`
grammar) yet sit unspawned — the only live merchant-shaped NPC is `piece_7`
Barrow, roving mid-plaza; (b) the ring wall **shipped solid**: the generator's
intended three 2-wide gate mouths were never cut because
`tools/gen_galath_city.py::Grid.hline/vline` test `(x, y) not in gaps` against a
tuple of bare ints — `(15, 0) in (15, 16)` is always `False` — so wall rows 0/31
and column 31 carry no openings and the CityIntro narration ("the ring wall is
broken by the north, south and east gates") overstates the geometry. The gate
exit markers still work (interaction-carried entry, the same philosophy as the
sealed compounds) — the defect is the missing physical mouth. (c) The book README
carries a stale census ("Counters (piece_5..10) sit unspawned") contradicted by
`piece_7`'s plaza spawn, and no doc records the campaign-piece placement-frame
model the validator/editor enforce (E13) — the model every future town placement
must satisfy.

**Root Cause / Motivation.** L44 moved the stores onto shipped engine scenes and
parked the counter pieces until interior coordinates were learned in-editor —
but merchant popup files bind per-piece (`pieces[].interactionFile`), not
per-step, so the street-side resurrection needs no in-editor work: it is pure
spawn data of the exact class already proven on this board (`piece_7` Barrow,
`piece_12` Corvin). The gate-gap defect is an API bug from the L42 rewrite:
the `gaps=` parameter is a coordinate-filter whose membership test compares
`(x, y)` pairs to ints, so every call site silently cuts zero cells.

**Approach Chosen.** (1) Layout contract gains `MERCHANTS` — four anchors on the
mirror-safe street band, each flanking a door bay outside every existing 2×2
footprint. (2) `build_galath_campaign.py::city_step()` spawns all four on every
street step (consistent presence), via the established `sp(...)` + `flipCity`
path — no new piece definitions, no new encounter files. (3) The dormant
`PropPlacer` gains the merchant anchors in its guarded footprints, so a future
props pass can never block a merchant cell. (4) The gaps API is repaired to
coordinate pairs and the three mouths re-cut (six rim cells across rows 0/31 at
x15..16 and column 31 at rows 15..16); `GalathCrossing.lvl` regenerated —
walls-only delta. (5) Docs: book README re-synced to the shipped board (true
census, merchant table, gate sentence, next-steps refresh, frost-bargain design
note), and `levels-lvl.md` gains the E13 placement-frame model with honest
provenance. (6) Store record + remote issue per the tracker-first convention.

**Alternatives Considered & Why Discarded.**
- Spawn the counters inside the shipped interiors (L44's parked plan): needs
  in-editor coordinate harvest per interior scene; keep parked — street-front
  merchants satisfy the directive today; the two are complementary, not either/or.
- Physical door prefabs (Dooleys `wddw` door grammar): unproven for user scenes
  and would unseal compounds the town design deliberately seals
  (interaction-carried entry, proven and cheap); rejected for this pass.
- Prop dressing for storefronts (stalls, signage, counters as scene constructs):
  blocked — the live library has no furniture props (L37 dead-prop census; L38
  Assets-tab census leaves only Chest/Potion Chest/Exit/Healing Fountain/
  destructibles); parked behind the engine-object placement probe.
- Repair the Vellum/Brakka FrostJavelin price duplication in the popup files:
  rejected — the "frost bargain" is written flavour (same enchantment, two
  vendors, price gap part of the joke); declare it in the README instead of
  churning content.
- Respawn shrines on the street: rejected — temple-precinct content, belongs
  with Yara's twin-shrine round, not the merchant pass.

**Key Design Decisions.**
- **Placement discipline (E13)**: campaign spawn coords are read against the
  board in BOTH frames — editor frame direct (`walls[y][x]`) and mirrored game
  frame (`walls[sizeY-1-y][x]`); Medium-piece footprints span
  `[y..y+1]×[x..x+1]` from the anchor; rim cells block footprints in both frames;
  both-frames-agree defects are errors, single-frame disagreement is warnings/
  notes. Every merchant anchor satisfies both frames with wall-free, rim-free
  cells — no gf_notes tolerated.
- **Frame coherence**: the campaign frame is the mirror of the grid frame
  (campaign `y = 31 − grid row`; E13's proven porch/door/compound adjacency);
  merchant "in front of shop" is frame-agnostic because anchors flank their door
  bays on the self-mirror street band — valid under either reading.
- **Consistent presence**: merchants spawn on every CityStreets step, matching
  doors/Barrow/Corvin, not district-only like city life.
- **Overlap policy**: merchant footprints disjoint from every existing piece
  footprint in both frames (stricter than the shipped board itself, where the
  door pairs and plaza cluster already share cells); single-cell anchor overlaps
  with porch heroSpawn tiles permitted (board-proven class: Corvin/Loafer/Vendor
  stand on plaza hero spawns today; L45 for markers).

**User Intent / Original Prompt.** Developer directives, verbatim and dated:
- 2026-12-30: "analyze the galath campaign town layout, we need actual constructs
  that represent buildings with merchants that can be interacted with in the
  front of each shop. analyze and report."
- 2026-12-30: "after full analysis, create a spec to fix the campaign town, and
  to update the docs as needed."
- Standing process constraints (on record in #7): no question tool, no
  preset-choice prompting; matching skill cards (docs/quickref/* + lessons
  catalog) load before workflows.

## 2. Not Included

- Prop dressing / storefront scene constructs (stalls, signage, market objects) —
  blocked by the live library (L37/L38); separate probe-then-pass.
- Physical door meshes or doorway splices — compounds stay sealed by design;
  door-prefab grammar unproven for user scenes.
- Interior counter spawns on the shipped scenes (L44's parked plan) — separate
  round after in-editor coordinate harvest; unaffected by this pass.
- Shrine spawns (`piece_9`/`piece_10`) — temple-precinct round.
- Wall-kit diversification, ground painting, terrain sculpting — town-identity
  pass, later (L41 tooling exists, parked).
- The 128×128 township (git history) — stays parked.
- `KitProbe_1` load failure (`wallKitsAbove` probe rows) — unrelated probe board;
  pre-existing baseline.
- Merchant piece definitions and popup content (products/prices/texts) — frozen
  by this pass except as the README declaration notes.

## 3. Requirements

- **R-1 (merchant placements)**: `tools/galath_layout.py` SHALL define
  `MERCHANTS` — four `(piece, anchor)` pairs in layout-frame coordinates:
  `("piece_5", (5, 15))` Marla (west of the Apothecary door bay),
  `("piece_11", (9, 16))` Brakka (east of the Smithy door bay),
  `("piece_6", (21, 15))` Vellum (west of the Scroll Emporium door bay),
  `("piece_8", (21, 16))` Yara (west of the Temple door bay). Each anchor's 2×2
  footprint `[y..y+1]×[x..x+1]` SHALL be wall-free and rim-free on the board in
  both frames, and disjoint from every existing campaign-piece 2×2 footprint
  (four doors, three gates, Barrow, fountain, Corvin, city life, rogues) in both
  frames. Single-cell anchor overlap with porch heroSpawn tiles is permitted —
  the class is board-proven today (Corvin, the Market Loafer and the Shy Vendor
  stand on plaza hero spawns in the shipped board) and L45-proven for markers;
  note the two west doors and the two east doors already share 2 footprint cells
  each on the live board, so the merchant disjointness here is stricter than the
  board itself.
- **R-2 (spawn wiring)**: `build_galath_campaign.py::city_step()` SHALL spawn all
  four merchants on every CityStreets step via `sp(...)` from `L.MERCHANTS`
  (flipCity conversion, rotation 0), alongside the existing door-marker and
  city-life spawns. No new piece definitions and no new encounter files — the
  popups bind via each piece's `interactionFile`.
- **R-3 (prop guard)**: `gen_galath_city.py::PropPlacer._footprints` SHALL
  include the four merchant anchors so the dormant props pass cannot block a
  merchant cell ("Pre-placed piece stands on Tile").
- **R-4 (gate-gap geometry)**: `Grid.hline`/`vline` SHALL interpret `gaps=` as
  `(x, y)` cell pairs; the ring-wall call sites SHALL pass the three mouths —
  top/bottom rows 0/31 at x15..16, east column 31 at rows 15..16 — and the
  regenerated `GalathCrossing.lvl` SHALL differ from the current grid exactly at
  those six mouth cells, in all three affected grids: walls and wallKits cells
  cut there, floors cells plate-less there (gap cells carry no plate, like every
  street cell); every other cell of every grid SHALL be content-identical. The
  regenerated file SHALL be normalized to the repo's CRLF worktree contract (the
  generator writes LF — lessons L40; the `.gitattributes` contract keeps the
  index LF, worktree CRLF).
- **R-5 (book README re-sync)**: the book README SHALL match the shipped board —
  the City-life census corrected (spawned: doors, merchants Marla/Brakka/Vellum/
  Yara at campaign coords, Barrow, Corvin, city life, rogues; unspawned: shrines
  only), the gate sentence updated (ring wall physically broken at the three
  mouths; markers stand in the mouths), the merchant positions + interactions
  listed, the frost-bargain two-price FrostJavelin design declared, and the
  next-steps list refreshed (resurrected counter items removed; probe-verdict and
  parked-round items kept).
- **R-6 (quickref placement model)**: `docs/quickref/levels-lvl.md` SHALL
  document the campaign-piece placement model — the two-frame checks (editor
  direct + mirrored game), anchor-anchored Medium 2×2 footprints
  `[y..y+1]×[x..x+1]`, the rim-blocking rule, the error/warning/note severity
  split — with provenance marked "our validated-tooling semantics mirroring the
  editor Problems panel (validator E13, panel count 1:1)", never as engine
  loader evidence.
- **R-7 (negations)**: MUST NOT regenerate `levels/Apothocary.lvl` (user-authored
  save); MUST NOT touch the ScrollEmporium/Smithy/TempleOfTheGods interiors or
  any shipped `LevelDefinition_*` step; MUST NOT add prefab placements or props;
  MUST NOT spawn the shrines; MUST NOT alter merchant piece definitions or
  encounter texts; MUST NOT use the question tool or preset-choice prompting;
  store artifacts land on `issues-data` with the remote issue opened first.
- **R-8 (sync discipline)**: after repo edits are validated
  (`tools/validate_book.py` 0 errors), the book deploys repo-authoritative
  (`tools/deploy_books.py`, globbed book name) and `tools/verify_campaigns.py`
  confirms the load; no instance-side editor save is pending (repo == instance
  for the two town files verified at spec time).

## 4. Success criteria

| ID | Criterion | Class | Instrument |
|----|-----------|-------|------------|
| SC-1 | `L.MERCHANTS` matches R-1 exactly (four pairs, layout coords, comments) | structural | Content read |
| SC-2 | Campaign spawns: every CityStreets step carries `piece_5 @(5,16)`, `piece_11 @(9,15)`, `piece_6 @(21,16)`, `piece_8 @(21,15)` (campaign coords); piece definitions unchanged | structural | YAML parse + diff before/after |
| SC-3 | The four merchant footprints are wall-free, rim-free and piece-conflict-free in both frames (doors, gates, Barrow, fountain, Corvin, city life, rogues disjoint) | structural | Assertion script over campaign.yaml spawns + .lvl grids (E13 convention) |
| SC-4 | Regenerated `GalathCrossing.lvl`: CRLF-normalized content diff over the walls/floors/wallKits grids vs the pre-fix file = exactly the six mouth cells per grid (rows 0/31 → `..` at x15..16; col 31 → `.` at rows 15..16), nothing else | structural | Grid content-diff script (line-ending-normalized) |
| SC-5 | Merchant anchors present in `PropPlacer._footprints` | structural | Content read |
| SC-6 | Book README matches shipped content: true census, gate sentence with mouths, merchant table (campaign coords + what each sells), frost-bargain note, refreshed next steps | structural | Content read cross-checked against campaign.yaml |
| SC-7 | levels-lvl quickref carries the two-frame placement model with E13 provenance labels | structural | Content read |
| SC-8 | `validate_book.py` on the book: 0 errors, 1 pre-existing note (Apothocary kit-2 note) — no new warnings/notes | behavioral | Tool run, before/after output diff |
| SC-9 | Instance loads: `verify_campaigns.py` reports Galath loaded; other books unchanged (KitProbe_1 pre-existing failure tolerated) | behavioral | Tool run + Player.log verdict read |
| SC-10 | Store record 8 exists (spec artifact on `issues-data`) with the remote issue open and body reconciled | structural | `gh issue view` + `git -C .issues status` clean on `issues-data` |

## 5. Dependencies

| Reference | Relationship | Status |
|-----------|--------------|--------|
| Analysis transcript (2026-12-30 session: merchant census, gap root-cause, E13 frame model) | Grounds R-1..R-4, R-6 | satisfied (this session) |
| Spec #7 (two-way sync standing rule) | Governs the R-8 deploy/verify cycle | satisfied |
| Spec #3 (store conventions: gh mutations, `issues-data` records) | Governs record creation | satisfied |
| lessons-learned/session-2026-12-24 (L37/L38/L42/L43/L44/L45) | Grounds blockers (props), sealed-compound philosophy, overlap classes, parked interior plan | satisfied |
| Shipped book (campaign.yaml, GalathCrossing.lvl, pieces/*.enc) | The object of every change; repo == instance at spec time for the two town files | verified — SAME |

## 6. Traceability

| Requirement | Success criteria |
|-------------|------------------|
| R-1 | SC-1, SC-3 |
| R-2 | SC-2 |
| R-3 | SC-5 |
| R-4 | SC-4 |
| R-5 | SC-6 |
| R-6 | SC-7 |
| R-7 | SC-2, SC-9 (scope + preservation) |
| R-8 | SC-8, SC-9 |
| (pass) | SC-10 |

## 7. Documentation Sources

| Source | Type | Location | Verification |
|--------|------|----------|--------------|
| Shipped book | artifact under change | books/Galath_Gallahads_Adventures/ (campaign.yaml, levels/, encounters/) | Read this session; merchant census and spawn coordinates verified by grep/YAML parse |
| Town generators + builder | code | tools/galath_layout.py, tools/gen_galath_city.py, tools/build_galath_campaign.py | Read; gap-membership defect reproduced (rows 0/31 + col 31 solid in the committed grid) |
| Validator (E-rules) | code | tools/validate_book.py + tools/bookmodel/lvl.py | Read; E13 two-frame footprint model + rim rule lifted from its proven comments |
| Lessons catalog | session record | lessons-learned/session-2026-12-24/README.md | Read; L37 (dead props), L38 (library census), L42 (dev-32 + two frames), L43 (roof constructs), L44 (parked counters), L45 (overlap classes) |
| Live instance | game data | `~/Documents/Battlemarked/Campaigns/Galath_Gallahads_Adventures` (symlink bridge) | Diffed this session — town files SAME as repo; verify tooling ran |
| Quickrefs | docs | docs/quickref/{levels-lvl,campaign-yaml,encounters-dsl}.md | Read before authoring; R-6 appends to the existing placement-frame section |

## 8. Cost Frame

- All SCs are structural content/grid checks; behavioral instruments are one
  `validate_book` run and one deploy + `verify_campaigns` cycle.
- Skipping the merchant pass leaves the developer's stated town goal unmet while
  every precondition (pieces, popups, spawn grammar, proven placements) already
  exists; skipping the gap fix leaves the board visibly contradicting its own
  intro narration for six wall cells of work.
- Risk is asymmetric: the placement discipline is the only failure surface, and
  it is fully scripted in SC-3 before any deploy.

## 9. Edge Cases

- **Condition**: an editor save lands between implementation and deploy.
  **Expected**: absorb wholesale, re-apply repo edits on the absorbed base,
  re-validate, deploy (standing rule); interior files are out of scope here, so
  the absorb is trivial. **Resolution**: R-7/R-8.
- **Condition**: the editor Problems panel disagrees with the validator on a
  merchant anchor. **Expected**: panel wins; relocate the anchor under the same
  R-1 discipline. **Resolution**: lessons convention.
- **Condition**: a hero drops onto a merchant anchor's single-cell porch overlap.
  **Expected**: legal (L45 class, board-proven); no displacement; stays on the
  standing play-verify list. **Resolution**: R-1 overlap policy.
- **Condition**: gap cells interact with gate-marker footprints.
  **Expected**: none — gate claims sit ≥2 cells inside the rim (rows 2..4 /
  27..30, cols 29..31 minus rim; E13 rim rule keeps col 31 clear of footprints).
  **Resolution**: R-4 + SC-3 script.
- **Condition**: piece-piece partial overlap is required later (denser town).
  **Expected**: loader tolerates partial 2×2 sharing — Corvin ∩ fountain and the
  west/east door pairs share cells on the shipped board today — but this pass
  introduces none; merchant anchors are disjoint by design, stricter than the
  live board. **Resolution**: R-1.

## 10. Completion gate

Every SC passes before this spec closes; PR carries the evidence transcripts
(validate_book before/after, grid diff, campaign spawn diff, verify_campaigns)
in its body; store artifacts land on `issues-data` with the record linked from
the remote issue.

## Amendments (approval day, 2026-12-30 — developer directive)

The developer added same-day scope: "the prior version of the map does not
show store fronts or look like buildings and one has grass floating in the
air as the roof — all this needs to be evaluated and fixed as a part of this."

Evaluation + fixes, all in the same PR (#10):

1. **Storefronts**: the layout contract (L42/L43, galath_layout docstring)
   claimed 2-wide facade door bays + house doors, but the dev-32 generator's
   `rect()` never cut them — the shops shipped as blank facades with boulder
   markers. Fixed: 2-wide mouths cut in the four facades (rows 12/19 at the
   bays) + matching house doors (rows 9/22). Same physical-mouth class as the
   gate mouths; shop entry stays marker-carried. (Supersedes the "sealed
   compounds" note in the approved spec.)
2. **Roofs**: plates render with the ground texture (user: "grass floating in
   the air as the roof"). Ground → `stone_ground_moss_aitw` (corpus-proven
   under 898 plate cells, DMC Level_2) — stone roofs + paved ground.
3. **Roof mechanisms ranked** (lessons L50): terrain-sculpted peaks (name-free,
   strongest — render unverified) and stairs prefabs (corpus-proven per-cell
   heights, name-aging risk). Both authored on TerrainProbe_1's new PeakRoof
   scene for the one-boot verdict. wallKitsAbove: loader verdict — rejects our
   glyphs ("unknown cell '0'"); KitProbe_1 repaired (rows retired) so the kit
   swatches load.

R-7 amendment: "MUST NOT add prefab placements" now applies to the shipped
book only; the TerrainProbe_1 PeakRoof scene carries one stairs prefab pair
as the probe the developer asked for. Galath itself carries no prefabs/props.

Store status: approved-for-implementation; implementation in PR #10
(https://github.com/michael-conrad/demeo-battlemarked-gamebooks/pull/10).
