# Session 2026-12-24 — lesson catalog

*(L1-L3: see session-2026-12-23; numbering here continues from that catalog.)*

## L4 — GUI-built levels are text-authorable artifacts (ground truth)
Editor save on Galath_Gallahads_Adventures (revision 0→1) revealed: built scenes land
at `levels/<Name>.lvl` (version 13, YAML grid format: kits/ground/sizeX/sizeY/floors/
walls/wallKits/prefabs/placements) and are declared in campaign.yaml `scenes:`;
loader accepts a campaign with `scenes:` while steps still reference LevelDefinition_*.
The editor also re-serializes: per-step `.enc` split, `2x2Exit` unquoting, metadata
refresh — content preserved losslessly (second confirmation of L1 round-trip).
ground: instance diff of the editor save + Player.log "5 loaded, 0 failed".

## L5 — metadata strings double as format validators and catalogs
`strings global-metadata.dat` yielded the full kit catalog (kit:PlebDungeon …
kit:PlebYthryn), ground-texture catalog, and `.lvl` validation messages (row/height
parity, "it names no kit, so its walls cannot be built", groundMaterials per-cell maps,
"scene format {0}, this build reads {1}") — enough to author .lvl text safely without
a metadata parser. Cheap evidence tier: single-pass strings on the game's
global-metadata.dat (23 MB, no tooling needed).
ground: docs/quickref/levels-lvl.md decode + this session's tooling.

## L7 — oversized-probe extraction of compiled limits
Compiled constants (IL2CPP) are invisible to string mining, but load-validation errors
interpolate them into Player.log. A deliberately-invalidate throwaway book (isolated
campaign, so it can't block real books) forces the message to print its arguments:
300x300 probe → "The Level can't be read: the size 300x300 is not between 3 and 128."
→ exact scene size bounds in one reload. Same shape works for any parameterized
validation message. Disposable probe removed after use.
ground: docs/quickref/levels-lvl.md size section; this session's Size_Probe_1.

## L9 — battlemap export is a render oracle for .lvl authoring
Battlemaps export to `Battlemaps/<Campaign>/<Scene>_<W>x<H>_Grid.png` (4096px for
128×128 ≈ 32px/cell + ~8px margin). Diffing the render against the authored grid
decoded glyph visuals per kit: `(a,kit0)=hedge`, kit-1 glyphs=stone, `(0,kit2)=
invisible wall-hole`, and confirmed 1:1 row/col mapping plus ~2-row stone height
bulge. It also caught a real authoring bug invisible in text: kit-2 cells punch
holes in straight runs — GalathCrossing regenerated kit-2-free and redeployed.
ground: docs/quickref/levels-lvl.md visual-decode table; this session's PNG +
authored .lvl cross-check.

## L11 — the custom/ prefix is the step→scene wiring, and the editor canonicalizes control flow
Editor-wired save (revision 2) ground truth: user scenes wire as `level: custom/<SceneName>`
(TownshipSquare_1 → `custom/GalathCrossing`, ApothecaryShop → `custom/Apothocary`); bare
names fail ("no Level called …"). The same save (a) generated a `spawnZones:` 4×4-cell
zone grid in the .lvl, (b) normalized hand-written goto-label conditional chains into
`if cond { block }` + linear fallthrough — semantically identical, canonical form
(door/custodian encounters round-tripped losslessly), (c) re-serialized CRLF and
comment offsets. Absorb instance saves wholesale; re-apply repo edits on the absorbed base.
ground: instance diff of the wired save; docs/quickref/levels-lvl.md wiring section.

## L10 — off-board spawns wedge the play path silently (and the playtest oracle)
Playtest entered the level (SelectingScenario → PlayingLevel, mesh bakes done) then
spammed "[InputDisplayPanelPresenter] Trying to show ... with destroyed view" with no
exception — UI unresponsive. Triggered by step spawn/piece coordinates (62–87 range)
placed on the SMALL engine board (LevelDefinition_C99_01_BasicTutorial, proven extent
~10–33) after a spawn re-point meant for the (unwired) 128×128 scene. Fix: revert
spawns to proven coordinates; re-point per-scene spawns ONLY in the same pass that
wires the step to that scene. Editor playtest + this log pattern = oracle for
silent play-path wedges. ground: this session's playtest log window + fix.

## L8 — superseded by L11: `level: <scene name>` was almost right; the missing key was `custom/`
Wiring `level: <scene name>` produced "[scenario_1 › ApothecaryShop (level)] There is
no Level called 'Apothocary'" — the field IS name-resolved but user scenes must carry
the `custom/` prefix (L11). The wired book was reverted to engine levels immediately
to restore playability (correct call given the unknown at the time).
ground: this session's load log; docs/open-questions.md.

## L6 — placement coordinate frame decodes from relative pairing
A single editor-arranged building (wall line row + door + wardrobe placements) fit
`placement_y = (sizeY-1) − wall_row + interior_offset` exactly for BOTH placements
(door +4, wardrobe +9, x shared with the wall grid). Treat as moderate-confidence
decode awaiting a second editor-placed save; walls v1 in GalathCrossing.lvl carries
no placements until verified. ground: Apothocary.lvl in-book sample.

## L12 — typed bookmodel + validate_book (and what it caught on first run)
tools/bookmodel/ (campaign/.lvl/.enc dataclasses + vocab) with tools/validate_book.py
CLI: loader-parity checks plus loader-invisible risks (per-level spawn bounds for
custom/ scenes by exact size, engine levels by observed-extent windows, unwired
custom/ references, collisions, encounter grammar via a real lexer/parser). On its
debut run it caught a real regression of ours: an unscoped str.replace while patching
TownshipSquare_5 had silently re-pointed the four STORE steps' spawns to plaza
coordinates — ApothecaryShop was off-board again (silent wedge) with no load error.
Both books now validate 0-error after scoped fixes; mutation test (off-board heroSpawn)
injects → loader-style error + exit 1. Unknowns always tolerate-and-warn, never
hard-fail: unknowns are evidence gaps, not validation failures.
ground: this session's validator debut + mutation test; roadmap/capability.yaml.

## L13 — mesh re-merge cost is payload-scaled; shipped sessions don't exhibit it
Comparative log study: Fort Bab (2) (shipped Emerald Tavern, standard play) merges
480 meshes once at level entry, re-merges nothing during hero moves (51 state
transitions, frames F:5436-F:8240), one 164-mesh static re-bake returning to the
world map. Galath's Crossing TownSquare_1 (custom 128x128, 776 wall cells): one
3,111-mesh merge batch right after PlayingLevel (bounded F:36302-F:36308), plus a
repeat full re-merge observed before the first move. Mechanism is global engine
behavior (static-set refresh also re-bakes overworld statics); cost scales with
wall-cell count x ~4 meshes/cell (Dungeon kit walls 3 wall + 1.4 trim meshes/cell).
Authoring budget: keep custom-level wall tiles in the low hundreds (or halve board
size) to keep merge stalls sub-second; record for the Discord bug report.
ground: this session's Player.log comparison; docs/quickref/levels-lvl.md.

## L14 — merge-payload ladder measured: linear ~3.9 meshes/wall-cell; no per-turn re-merging
MeshProbe_16/32/64 probe books (same proportional township pattern, single step,
no-op encounters) + the 128x128 township, played 17 move-overlay openings each.
Entry UserLevel merges: 234 (60 cells), 658 (172), 1,558 (396), 3,111 (776) —
linear at ~3.9 meshes per wall cell (Dungeon kit walls ~3 wall + ~1.4 trim
meshes/cell; Tower hedge ~3/cell); no superlinear board-dimension component.
ZERO merge batches during movement on all boards (per-turn re-merge hypothesis
dead); the recurring stall is the entry merge running after the board is visible
(feels like "between moves"). Frame windows bounded 3-6 logs each. One earlier
playtest session showed a second identical batch at first move — did not recur on
probes or standard play; flagged unconfirmed (editor-playtest ordering artifact?).
ground: this session's Player.log three-session ladder; roadmap books.yaml.

## L15 — TWO costs on user-built levels: logged entry-merge (tile payload) + unlogged per-move hang (board area)
Player felt-ladder across the probe series: per-move hang noticeable at 64x64+, not
at 32x32/16x16 (threshold between ~1k and ~4k tiles), and MeshBaker shows ZERO
batches during movement at any size. So the every-move hang is a separate,
unlogged per-turn cost scaling with board TILE COUNT (movement-overlay style
whole-board computation candidate); the MeshBaker entry merge scales with wall
cells (~3.9 meshes/cell) and runs once per entry. Earlier "entry merge explains
the per-move feel" claim (L14 wording) is superseded. MeshProbe_128 added
(64 pattern at 2x scale, 804 wall cells) to complete the payload ladder; per-move
feels at 128 confirmed unplayable via Galath sessions.
Authoring guidance: keep user-level scenes <= 32x32 for smooth play until the
engine moves the per-turn pipeline off the main thread.
ground: probe sessions (17 moves each, zero baker batches) + player reports.

## L16 — the per-move hang is friendlyArea-mode work; hostile sidesteps it at any size
Player flipped MeshProbe_64 and MeshProbe_128 steps to `friendlyArea: false` in the
editor (instances, revision 2): the every-move hang **vanishes, including on 128x128**
with no changes to scene assets. Cost 2 (unlogged per-move stall, scales with board
tiles, zero MeshBaker lines) is specific to **friendly/free-movement mode** — that
pipeline recomputes over the whole board per move. Shipped friendly levels stay cheap
only because they are small. Two independent costs stand: (a) entry merge ∝ wall cells
(L14); (b) per-move hang ∝ tiles, friendly-only, perception threshold between 1k and
4k tiles. The editor save also yielded the shop-step schema (type: shop,
shop.slots[kind: class/potion/general]; no level/spawn/encountersFile) and its probes'
encounter-file renames (scenario_1.Town.enc → ProbeStep.enc where steps were touched);
bookmodel + validator grew the shop-step schema accordingly.
ground: instance diffs of the flipped saves + player report ("addressed it, even on
128x128").

## L17 — scenario-per-location: the world map is the hub (official pattern)
The city book v2 drops the step-circuit entirely: one scenario per location (city +
4 interiors), each level referenced exactly once — the official pattern confirmed by
Sample_Campaign_-_Fort_Babris (4 scenarios incl. a "Return to Emerald Tavern"
marker; day/night tavern as two level defs; no repeated level refs). Transitions are
door piece → `goToWorldMap()` → marker selection; interior exits and city gates use
the engine `2x2Exit` marker piece with a spawn-entry `interaction:` override to a
step-level popup encounter (pattern from the old apothecary BackToStreet). Board
state resets per scenario entry (engine-inherent); gold/cards/Campaign flags persist.
ScenarioStep flags re-arm: slum ambushes genuinely re-roll. Cost of the old circuit
(fresh town board per shop visit, ~merge each) is paid only when actually entering.
Creature/enemy schema for rogues ported from the sample: kind=creature + view + hp/
attack/movementRange + cards + meleeAttack + aiBehaviour + barkGroup + spawnWith; the
enemyLists random-roster (veryCommon..rare with spawnCards) remains probed later.
ground: Sample_Campaign_-_Fort_Babris campaign.yaml decode + validator green on the
rebuilt Galath_Gallahads_Adventures (5 scenarios, 4 custom scenes, 14 pieces).

## L18 — chained circuits: Babris's step-chaining applied to the city; flow locked
User requirements locked: overview map ↔ town (gates → overview map), shop doors →
dedicated interior level directly (no world-map hop), shop exit → back on the town
street. Mechanism ground truth from Sample_Campaign_-_Fort_Babris encounters:
goToNextStep() chains through scenario steps and into the NEXT SCENARIO at list end
(tavern night loads directly from the keep's tail-exit interaction2); scenarios
unlock via Campaign flags referenced by unlockRequirements (comment 25 in the tavern
intro); spawnInteractable can place a piece with a custom `interaction:` mid-scene
(2x2Exit with interaction2/BackToStreet); `move(actorId: HeroMain, at: [[x,y]])`
positions cutscene actors; `setFreeVision(allowFreeMovement/allowFreeVision/
areaIsFriendly)` toggles free-roam per encounter. Applied: 9-step single-scenario
circuit (5 city copies at porch spawns + 4 interior floors), canonical door gating
on Campaign flags, gates → goToWorldMap. Direct jumps necessarily re-instantiate the
city per return (per-step engine model); true persistence would need the
clearLevelForCutscene transformer (probe parked).
ground: Sample encounters full decode + user decisions (full circuit, direct jumps,
no world-map hop for shops) + validator green/deploy.

## L19 — the validator must mirror engine structural rules; builder constants are raw strings
Engine error at 22:34: piece_12.enc "[piece_12] On line 15, popup has no end entries"
— a statement after the option/else chain inside a popup breaks the loader's popup
accounting. Our grammar validator parsed these fine (looser than the engine), so
parser-green shipped a broken file. Fix: bookmodel/enc.py now enforces E1 (nothing
may follow a popup's option chain — the popup closes right after options; page may
not trail options) and E2 (every option body AND else body terminates with `end;` or
`goto`) — each Player.log structural error becomes a permanent validator rule.
Second bug in the same cycle: the builder constants built .enc escape sequences
through non-raw Python strings ("\\\\n", \\\\") and collapsed to bare quotes, splitting
strings mid-line ("unexpected character '—'"); rule for builders: encounter-template
constants are raw strings (r'''...''') so the .enc bytes match the sample corpus
exactly (literal \n, \\"). Also absorbed: pathspell discipline — book name
Galath_Gallahads must be resolved via ls -d glob, never hand-typed.
ground: Player.log 4932-4933; validator now red→green on the same corpus.

## L20 — the community corpus decodes the scene format's real 3D layers
Downloaded editor-built campaigns (Dragon_Castle_2, Campaign_Take_Me_To_The_Greek —
source zips also in books/OneDrive_1_12-27-2026.zip) decode every missing layer:
- `floors` (per-cell digit): on a WALL cell the digit is the wall's height in
  storeys ('0'=1 storey, '2'=3 storeys — Dragon_Castle); no digit = fence-height
  (Dooleys garden walls). On an OPEN cell a digit is a floor plate/ceiling (the
  roof). 1-storey walls need no wallKitsAbove. This is "buildings look like
  buildings" — v6 Galath now paints '0' over every stone wall cell (2,968 cells)
  and all-'0' interiors; hedges stay fence-height.
- `terrain` = corner-grid heightfield: 2*SIZE+1 rows of 2*(2*SIZE+1) chars, i.e.
  (2N+1) two-char base-20 pairs per row (dv '0'-'9'=0..9, 'a'-'j'=10..19; value =
  dv(a)*20+dv(b)). Loader-proven by its own rejection lines ("expected 33 rows,
  got 16" / "row 0 has 33 characters, expected 66"). Marks layer = terrain-brush
  bookkeeping (painted x on open floor-less cells, correlates with painted
  corners). Terrain rarely overlays walls (Dooleys 0, Dragon ~1%) — it is ground
  height, NOT the wall blocker.
- `groundLayers` = list of {rows: (2N+1)² char masks, texture: name} — texture path
  masks. `terrainOverlay`, `atmosphere`, `music`, `lighting`, `decorations`,
  `prefabs` (prop/door + placements w/ level+turns) all observed.
- `walls` blocks by default (engine: TileFlag Walls-per-side + "CanWalkThroughWalls"
  as an exception); `wallKits` is OPTIONAL (Dooleys has none). `else` AFTER an
  option block IS legal (Greek corpus uses `option(check:...) { } else { }` in an
  editor-saved file); the loader only rejects else in non-option positions.
ground: dragon/Greek .lvl dumps; Player.log UserCampaigns load errors; TileFlag metadata.

## L21 — validator now models terrain/marks/groundLayers/wallKitsAbove + floors digits
bookmodel/lvl.js→lvl.py: terrain geometry rules mirror the loader error strings;
community levels parse 0 errors; wallKits-optional rule added; 'decorations' and
co. tolerated. Stray: OneDrive zip in books/ skipped by the dir-scan filter;
TerrainProbe3 (the 33-char-width width-bug variant) deleted from repo + instance
(it rejected the whole probe book); TerrainProbe1 = flat control, TerrainProbe2 =
single raised pad (pair rows 11,13..19 × pair cols 22..27, value '01').
ground: validate_book.py all green incl. community corpus self-test.

## L22 — the editor's Problems panel decodes; encounter-id scope + dead-code rot
The editor Problems panel (finally screenshotted) reads: 1 blocking = unreadable
level (TerrainProbe3, 33-char terrain rows — deleted); warnings = "Event has no
name" (encounter without display string), "Nothing happens when this runs"
(end-only body), "Heroes can't leave this Encounter" (step without exit
transition or POI/exit marker). All mirrors now feasible in the validator later;
probe books got named + non-empty + exit encounters (2x2Exit + interaction →
goToNextStep/goToWorldMap; steps need encountersFile).
- Duplicate encounter ids WITHIN a scenario are editor-legal (sample campaign
  ships Intro ×4 inside scenario_3); the user-visible "duplicate encounter
  names" in Galath came from dead leftovers the builder had stopped writing:
  Enter* door encounters ×5 + BackToStreet ×4 + stale chained-shop exit text.
  Builder rewritten to own ALL step files again, per-step unique ids
  (LeaveCity_N, SlumGateWarning_N, BackFromX) with matching interaction binds.
- Editor toolbar decode: walls-grid char = Height trichotomy ('0' Full,
  '1' Half, '2' Open per Dragon corpus) + alpha types (hedge 'a', also 'b',
  'B', 'C' unexplored). Kit char on a wall is an independent STYLE axis — the
  apothecary's 5 "invisible" cells are its 4-wide door frames (kit-2).
- "Movement: Block Walking (9)" is a real editor paint tool (the no-walk
  painting; metadata: noWalk/MarkCells/CanBeMarked) — if walls still don't
  block in Galath, a Block-Walking editor save over a few cells decodes it.
ground: user Problems-panel screenshot; builder histogram 0 dupes; validator
green on all books after rebuild.

## L23 — walk-blocking VERDICT: walls block, no extra layer needed
In-game probe verdict (user, fresh boot): characters move freely on the board and
cannot walk out of the wall ring. Walls block movement by default at runtime —
the earlier "highlights through walls" impression was the missing floors layer
(v5 city had none; v6 floors everything), not a broken walk field. The
noWalk/walk guess-fields in the probe levels were tolerated-but-unknown keys and
are now removed. Editor piece-fit checker additionally requires walkable surface
(floors/terrain plates or enclosed interior); the runtime move layer does not.
WalkProbe_1 retired after decode (deleted from repo + instance).
ground: user play verdict Dec 27; Player.log last boot 14 loaded, 0 failed.

## L24 — Galath's 65-issue Problems panel decoded (three families, all fixed)
1. "Another Encounter in this Location has the same name" x5 = the five steps
   named "The Streets": step displayNames must be UNIQUE within a scenario
   (renamed The Streets (1/5)..(5/5)); validator rule E4 added.
2. "This Node never runs, no wire leads to it" (Marla/Vellum/Barrow/Brakka
   counters, Corvin) = `else` bodies: the editor has no else node type (its own
   older string: "Node type the Editor doesn't know: else"); loader tolerates
   else-after-option at runtime but the wire graph orphans it. Stripped from all
   pieces; counters now sample-shop shape (locked options + goto _counter);
   Corvin's charisma check keeps success-only. Validator E3 added (else → error).
3. Description over editor bound (310/300) → trimmed (219).
Labels/gotos/faceEachOther remain corpus-proven shapes (sample uses forward,
backward, and loop-back gotos plus faceEachOther in piece events).
ground: user's editor panel screenshot; builder rebuild; validator green.

## L25 — linter expanded to E5..E9 (all decoded editor families now mirrored)
- E5 (enc enc.py): encounter without display name → warn ("This Event has no name").
- E6 (enc.py): body only `end;` → warn ("Nothing happens when this runs").
- E7 (lvl.py): level with no floors, no terrain AND no walls → warn (probe: every
  placed piece reported unwalkable). Editor-authored apothocary (walls, no
  floors/terrain) exempt — walls suffice at runtime.
- E8 (validate_book.py): level step without 2x2Exit spawn and without a
  goToNextStep/goToWorldMap event → warn ("Heroes can't leave this Encounter").
  Step dataclass: st.enemies (EnemySpawn), st.encountersFile.
- E9 (validate_book.py): spawn/enemy tiles checked in BOTH placement frames —
  game frame y' = (sizeY-1)-spawn_y (fountain-bug proof) vs editor frame raw y.
  Both-frames-wall = error; one-frame = warn ("game/editor disagreement").
- Caught+fixed by the new rules: porch hero spawns re-placed to street rows
  63/64 (open in BOTH frames — the old row-61/62 choices read as walls in the
  editor frame after flipping), temple hero pair to y=4, and 14 piece events
  given display names (13 titles in Galath + Agent_Prototype probe).
- Remaining 19 Galath warns = intentional one-frame placements: gates (game
  frame = gate mouth in the cleared ring gap; editor frame = ring wall) and the
  four bay marker stones standing in the bay middle (design-accepted).
ground: linter runs on all books 0 errors; builds deployed; staged.

## L26 — the "Node never runs" rule, proven by the ShapeProbe matrix
ShapeProbe (books/ShapeProbe_1, disposable harness) isolates the editor wire
graph's orphan trigger with character-preset pieces (object preset is never
graphed — v1 probe was a false negative):
- `faceEachOther();` + a `goto <label>` inside a locked option body =
  3 "This Node never runs" warnings per such option (ShapeH: 2→6; ShapeK: 1→3).
- ShapeL (same minus faceEachOther) clean; ShapeM (faceEachOther + speaker +
  locked options ending INLINE, no label/goto) clean; ShapeA/F plain popups
  clean; ShapeB sample-shop loop without faceEachOther clean; ShapeC/I
  forward-labeled if-gotos clean (door/shrine markers never needed a fix).
- Editor graph node labels in breadcrumbs: "Interaction Event › Node N" = the
  Nth option of the flagged popup.
Fix shipped: faceEachOther lines dropped from piece_5/6/7/11 (counters keep
speaker + locked options + goto loop). Linter E10 added (faceEachOther +
option-body goto → warn). Predicted Galath panel after reload: 19 = the
documented one-frame placements (gates in cleared gaps, bay markers).
ground: user ShapeProbe v2/v3 panels; linter 0 errors/19 intentional warns.

## L27 — placement warnings zeroed; popup page length decode (350)
The editor's two placement warning families match linter E9 1:1 and split by
message: "This Piece doesn't fit… off the Board, on a blocked Tile or across
a wall" vs "Pre-placed piece 2x2Exit stands on Tile [x, y], which can't be
walked on". All of them were resolvable with double-frame-open placements:
- east gate exit marker (127,62)→(127,63): spawn row 63 sits in the cleared
  gate gap in the editor frame AND flips to the gap in the game frame.
- bay door markers (dx+1, 60)→(dx, 60): stand in the 1-wide cleared slot
  instead of the bay's middle wall column.
- interior exits [11,17]/[9,13]/[14,21]→[11,16]/[9,12]/[14,20]: one tile
  inside the door hole, off the border ring the editor checks.
- NEW DECODE: popup page text limit = 350 chars ("Page 1 is 420 characters
  long, but the popup has room for 350. Shorten it.") — CityIntro trimmed;
  linter E11 added (page > 350 chars → warn).
Galath counts: 65 → 37 → predicted editor badge after reload = 0-1.
ground: user panel screenshot decrements; linter 0 errors.

## L28 — linter discipline: editor-visible defects are ERRORS (per user)
Promoted to error: E4 (duplicate step names), E5 (event without display name),
E6 (empty encounter body), E7 (no walkable surface at all), E8 (step without
exit), E9 one-frame placements, E10 (faceEachOther + option-body goto), E11
(page text > 350), description > 300, malformed/short heroSpawns, placement
storey/turns outside ranges, malformed spawnZones. Remaining warnings are
catalog/informational only (unobserved kits/textures/fields, kit-2 style note,
approximate engine-window bounds). MeshProbe_16/32/64/128 retired (spent bare
board probes — their empty ProbeIntro/no-exit shape fails the new bars; their
size-limit verdicts live in this log + lessons). Repo = live book (Galath,
0 errors) + harness/probes with pending verdicts (ShapeProbe regression
harness, TerrainProbe pending T2) + Agent_Prototype. Deploy only ever needs:
python3 tools/deploy_books.py <book> — prune only when a book file was deleted.
ground: user directive; validator all-books 0 errors.

## L29 — 2x2Exit footprint decode ([y,y+1]x[x,x+1]) + the 20-warning round
Editor's last 20 warnings fully accounted for and fixed:
- DECODE: 2x2Exit spans [y, y+1] x [x, x+1] from the anchor (proven: east
  (127,65) and south (62,127) flagged "off the Board" (cols/rows 128), north
  (62,0) clean while its footprint fits). linter E12 added (both frames).
- Placement bugs found & fixed while revising:
  (a) north gate marker was spawning at (62,0) — the SAME coords as south —
      stacking both exit markers at the SOUTH gate; there was no piece at the
      north gap at all. north now (62,1)->spawn(62,126) (footprint straddles
      the flip seam: editor reads south gap, game reads north gap — both open).
  (b) Barrow stood at (76,55)->temple-block wall in the editor frame; moved to
      the avenue (62,72): open in both frames, still market-height.
  (c) fountain (55,70)->(55,63): street rows 63..64 in both frames.
  (d) frame-probe chests deleted from layout (frame confirmed).
Predicted editor badge after reload: 0.
ground: user "0 errors 20 warnings remain"; metadata UserLevelFootprint/
PropBlocking/TileKinds + ForceOuterRingBlocking (the 1-square border rule).

## L30 — the final 10: 2x2 footprints of every piece (E13 model finalized)
The editor's remaining 10 = Medium-piece footprints [y,y+1]x[x,x+1] crossing
wall rows/columns in ITS frame — my 1x1 E9 missed them. Fixes:
- shop bays widened to full 4-tile doorways (facade + recess 18..21/36..39/
  50..53 all cleared): the 2x2 door markers now fit inside the doorway
  (3 markers; temple marker already spanned its cleared 74/75).
- piece_6 (Scroll counter) off the row-8 stub; piece_8 (Selune shrine) + the
  two temple heroes off the row-3 stub; piece_14 (Alley Thug) into band-
  interior row 86 (was on a band wall row).
Linter E13 (footprint, both frames): editor-frame blocked/off-board = ERROR
(the editor's count, 1:1); game-frame = note (runtime visual) except fully
embedded (>=3 cells) = error. Design-intended alley straddles stay silent-ish
(notes only). Post-fix linter: Galath 0 errors; predicted editor badge 0.
ground: user badge counts 55→37→10; linter error counts matched the editor's
families 1:1 at each round.

## L31 — ForceOuterRingBlocking: the outermost ring is force-unwalkable (both frames)
The last 10 badge entries = gate 2x2Exit markers touching the board's outermost
ring: south (row 0) "can't be walked on"; east (col 127) / north (row 127)
"doesn't fit". This is the long-standing "(1 square)" border. Metadata
vocabulary: ForceOuterRingBlocking. No 2x2 footprint may sit on a ring cell, so
gate markers moved ONE TILE INSIDE the ring:
  east  (125,64)->spawn(125,63)   footprint cols 125..126, rows 63..64
  north (62,2)  ->spawn(62,125)   editor frame: rows 125..126 (south side, open);
                                  game frame: the north gap side (the flip)
  south (62,125)->spawn(62,2)
E13 extended: any ring cell joins BOTH frames' bad-sets (editor and runtime
agree the ring blocks; a footprint there is an ERROR). Post-fix validator:
Galath 0 errors. Predicted editor badge: 0.
ground: user screenshot (10 warnings, all exit markers on ring); metadata
ForceOuterRingBlocking; prior walk-verdict "board borders always block".

## L32 — MILESTONE: editor badge 0 ("This Campaign is ready to play")
User screenshot Dec 27: Problems panel empty, badge ✓0, description 219/300.
Full arc 65→37→20→10→0, every family root-caused and mirrored as linter
E-rules: dup names/empty events (E4-E6), no-exit (E8), footprints 2x2 all
pieces (E13), 2x2Exit span (E12), ForceOuterRingBlocking ring (E13 ring),
orphaned else/faceEachOther (E3/E10), popup 350 (E11), one-frame spawns (E9).
Editor live-reload confirmed via log (registry rescans; count tracks instance).
The linter now predicts the panel 1:1 — validate 0 errors == editor 0.
ground: user screenshot; all rules hold across deploys + reloads.

## L33 — the "deletion" panic was MY OWN Gallahds typo (standing lesson proven)
The on-disk book name is Galath_Gallaha**ds**_Adventures (od-verified); my typed
paths kept saying Gallahd**s** (missing the a) → every typed path returned
ENOENT ("folder deleted!") while glob-based commands worked. "Flapping" =
alternating typed/glob invocations. NOTHING was ever deleted from the repo;
the opdc reflog activity (user's parallel PR work) touches only opdc/ docs.
RULE (already in the requirements, now burned in): NEVER hand-type the book
name — glob it: B=$(ls -d books/Galath_Gall*/ | xargs -n1 basename).
REAL findings from the same hour:
- The editor's .lvl writer re-serializes digit-only rows UNQUOTED; the next
  load YAML-parses them as ints (ScrollEmporium/Smithy/TempleOfTheGods
  instance floors collapsed to int rows after the user's editor save at
  23:06). E14 added to lvl.py: any non-string floors/walls/wallKits row =
  ERROR ("re-deploy from the repo"). Re-deploy restored the mangled interiors.
- Editor round-trip of GalathCrossing: every field re-serialized IDENTICALLY
  → our level format is exactly the editor's; the "no buildings" report is a
  rendering/kits question, not a format bug (buildings = 1-storey PlebDungeon
  wall rings = "walls and rocks" to the eye).
- Metadata kit catalog (7 families): PlebDungeon/DungeonMossy/
  DungeonOfDeath/TowerOfTwilight/Hotenow/Frostkeep/Ythryn (+ PlebAutoTiling,
  LevelSoftRoof, roof/roOffset tokens; wallKitsAbove = storey-keyed upper
  wall layer we do NOT emit yet).
- ShapeProbe_1 deleted from the INSTANCE (10→9 "loaded" in log) — probe
  cleanup, presumably user/editor-side. Repo copy untouched.
ground: this session's forensics; editor round-trip diffs; metadata greps.

## L34 — the prop/fixture system decoded + the city gets dressed + KitProbe
User verdicts locked the visual language: (a) Dooleys (community pub) renders
as an OPEN-TOP walled map with doors and fixtures — no buildings — so our city
was already rendering "as the engine expresses it"; (b) the Babris castle/keep
(shipped Frost Keep scenes) shows ROOF FIXTURES as placed prop pieces.
DECODE: `.lvl prefabs[]` = prop TEMPLATES {id, name, kind: prop|door|ladder,
cells: footprint mask (x/w/d), heights: per-cell world floats}; `placements[]`
= instances {prefab, id, x, y, level: storey, turns: 0..3}. 141 unique prop
names harvested from the reference corpus (benches, tables, crates, kegs,
banners, lampposts "Wood Beam Lantern 01" h=2.5, braziers, pillars, a 4x3
carriage, a 2x2 well, a 3x3 tent (canopy), rubble, bookshelves...). No
standalone "roof" prop exists in the mod corpus; shipped scenes' roofs are
engine-side assets.
CITY v7: 30 prop placements (market stalls/tents/tables/crates/well/carriage +
temple pillars/braziers + avenue/street lamp posts + interior fixtures in
Scroll/Smithy/Temple via new INTERIOR_PROPS). PropPlacer GUARDS every
placement on open '.' cells (skips + reports otherwise) — 5 skipped (alley
mouths are walls; slum dressing deferred to avoid blocking 1-wide alleys:
PropBlocking means props block movement).
KitProbe_1 (disposable probe, books/ + deployed): 40x40 board — 7 kit swatch
rooms (TowerOfTwilight/Dungeon/DungeonMossy/DungeonOfDeath/Hotenow/Frostkeep/
Ythryn, 1 storey w/ door gaps), a 2/3/4-storey ladder (floors digits 1/2/3),
and wallKitsAbove tests (storey 1 full plate = ROOF TEST vs storey 2 wall
ring = FACADE TEST); spawns/exit in the neutral band rows 19..20 (BOTH
placement frames open there — file row r and game row (sizeY-1)-r must both
be clear; boxes at file rows 5..9 flipped to rows 30..34 caught E13/E12).
Scaffold from ShapeProbe (scenes[] declaration REQUIRED — its absence
crashed the validator's board lookup). Validator: all books 0 errors.
ground: user Dooleys + Babris verdicts; corpus prefabs/placements dumps.

## L35 — city life shipped: moods, wanderers, gate dressing (all corpus-proven)
AI-behaviour enum mined from il2cpp class names: BloodHound, BuffingBrawler,
Default, FollowPlayer (proven Dragon_Castle piece_7), GlassCannon,
MoveTowardsPositions (wanderer — needs a waypoints field, SHAPE UNKNOWN,
deferred), RangedSupport, Skittish (class exists, corpus-unproven),
SkittishCompanion, SkittishScrapper (proven ×2 Dragon_Castle — attack-or-flee),
Sequential.
SHIPPED: piece_13 Cutpurse BloodHound → SkittishScrapper (slum attack-or-flee
moods per plan); NEW piece_15 Market Loafer (view Ailin, hp 10, attack 0,
ai=FollowPlayer — tag-along city life, spawn Streets_1+5 at (75,66));
NEW piece_16 Shy Vendor (view Zedokar, ai=Skittish — one-instance probe of the
unproven value; spawn Streets_1 (80,64), the both-frame street row). Enemy
spawns must sit in cells open in BOTH frames: vendor (80,63) layout→spawn
(80,64) — (80,66) had a game-frame touch (facade row mirrored).
GATE DRESSING (guard-checked): lanterns at east (124,61)/(124,64), north
(61,3)/(65,3), south (61,124)/(65,124) + Wooden Bench 01 pairs by the fountain
green. spawnZones/director deferred (corpus has no city-style usage).
BUGFIX: builder rebuilds pieces from scratch, so NEW defs must append
UNCONDITIONALLY — an "if not in old_pieces" guard starved them →
"There is no Piece called 'piece_15'" (E-rule on spawn↔def wiring caught it).
NOTE: git transient refusals when the opdc session's checkouts brush the index;
simply retry — index contents verified healthy each time.
Validator: all books 0 errors (21 informational notes). ground: metadata enum
mines; corpus aiBehaviour census (10 values, 3 proven).

## L36 — the 102 decoded: props are BLOCKING, prop names age, creatures need melee
Panel wording (Dec 28 screenshot) decodes three families:
1. "This Creature can't do anything in a fight. Choose a Default Melee Attack
   or add Cards." — a creature piece needs `meleeAttack:` (or cards). Market
   Loafer + Shy Vendor lacked it → FIXED (meleeAttack: MeleeAttack).
2. "This Level uses 'Table Rect 01a', which is no longer in the game." — prop
   NAMES from the community corpus can be dead in the current build (the
   catalog lives in Unity bundles, not metadata; Wardrobe 01 IS alive, so the
   naming scheme holds). Dead names = one warning per level per name.
   Dropped: Table Rect 01a, Banner Zhentarim, Wood Crate 01 from the crossing
   (replaced with keg/sign); awaiting the user's full dead-name rows.
3. "Pre-placed piece_4 stands on Tile [74, 67] ... can't be walked on in this
   Level" + "This Piece doesn't fit here... on a blocked Tile" — **prop tiles
   BLOCK placements for campaign pieces in the mirror frame** (74,67) =
   marker (74,60) mirrored onto the tent's cells. New E-rule territory:
   props must avoid every campaign-piece footprint (both frames). The
   generator now computes PROTECTED cells (door markers ×4, exits, guard,
   Barrow, fountain, rogues, loafer/vendor, plaza) and PropPlacer skips
   collisions; validator E-rule to follow if the editor disagrees again.
Dressing v7.1: 34 placements (15 lanterns, 4 pillars, 2 tents, 2 kegs,
2 braziers, 2 benches, well, meat/hide racks, carriage, sacks, pot, sign).
Creatures: Loafer (FollowPlayer) Streets_1+5, Vendor (Skittish) Streets_1.
Validator all books 0 errors. ground: user's 102-badge screenshot rows.

## L37 — props retired pending live names + the 1-column guard bug root-caused
Badge 102→90 confirmed: creature-melee family GONE, prop-collision family
persisted. ROOT CAUSE of the guard failure: PROPS cells were built as
[["xxx"], …] (list-of-list-of-string!) — len(cells[0]) == 1, so every prop's
guard checked only a 1-column sliver while "".join still WROTE full-width cell
strings — the editor (correctly) blocked a 3-wide tent's tiles under the
temple marker's mirror footprint. Fixed nesting (["xxx"] * 3 etc.).
DEAD-PROP CENSUS from the panel (each row 'no longer in the game'): Table Rect
01a, Banner Zhentarim 01, Stack Of Sacks 01, To TBrazier 01a, Wood Beam
Lantern 01 — the whole stale-corpus vocabulary ages out; metadata has no prop
names and data.unity3d yields nothing via UnityPy either (catalog is
bundle-internal). DECISION: props fully retired (v7.2: ENABLE_PROPS=False in
gen_galath_city; dressing code + guard stay armed for one-switch re-enable)
until a live prop list exists — source of truth = the editor's Assets tab
(bottom-left panel + Filter field). User-authored Apothocary.lvl keeps its
Wardrobe 01 prefab untouched (panel will name it if THAT name is dead too).
Deployed, instance identical, validator all-0.

## L38 — the live catalog census + supported-piece city life ships
ASSETS TAB (live library, current build): Points & Objects = Chest (Mimic/
Nordic?), Exit L/S, Healing Fountain, Hero Start P..., Potion Chest ONLY;
Destructibles = Rats Nest, Vortex Barrel, Water Bucket ONLY. Furniture props
are GONE from user campaigns — community books' props are legacy placements
from an older library. Creatures tab = live roster incl. Rat, Healing Spirit,
Mimic, Nothic, Skeletons, Kobolds, Goblins, Ice/Smoke/Magma Mephits, Myconids,
Troll, Frost Giant, Giant Raven, Uthgardt lines, Guardian of ..., Pile of
Bones, Repeating B(allista?), Skeletal Scribe, Radical Elf Fi...
SHIPPED (proven grammar only): piece_17 Temple Spirit (view HealingSpirit,
Skittish, Streets_4 (82,50)); piece_18 Alley Rat (view Rat, Skittish,
Streets_3 (58,74) — 2-wide boundary street fits the 2x2 footprint; slum
alleys are 1-wide so NO footprint fits there); piece_19 Temple Warden
(view AravilarDurothil, interactable + bark popup, Streets_4 (79,58)).
OPEN: engine-object placement grammar (chests/destructibles) — get it by
asking the user to drag ONE Rats Nest + ONE Potion Chest in the editor and
SAVE, then diff the campaign for the editor's own piece def shape.
ground: user screenshots (all four assets tabs); validator 0 errors.

## L39 — 'SoftRoof': the level property the roofs were hiding behind
User verdict: "Babris has roofed areas" — Fort_Bab books' steps reference
SHIPPED LevelDefinition_* scenes; roofed keeps = shipped levels authored with
level properties. Metadata property-registry run contains **SoftRoof** between
spawn-zone fields (MaxNumberOfUnitsPerZone..., ActivePowerIndexInLevel,
SoftRoof, MaxNumberOfUnitsOnBoardHardCap...). Dooleys is open-top = it simply
doesn't set it. MOD KEY MAPPING: our .lvl keys are these property names, so
`softRoof: true` added to scene() on every generated level (crossing + 3
interiors; KitProbe untouched). The hypothesis: SoftRoof auto-roofs the
enclosed wall rings (shop pockets, compounds) — the missing "buildings"
mechanism for user levels. Validator treats it as an unobserved field
(note-only). If the editor's 3D view shows roofs after reaload → the v8 city
is roofed citywide; if unknown-field flag → revert the one flag.
ground: metadata property-name run; Fort_Bab campaign level refs; user report.

## L40 — git CRLF contract + editor-save recovery flow
Settings: .gitattributes now declares `*.lvl/*.enc/campaign.yaml text
eol=crlf` (the editor's native endings; index stores LF, worktree CRLF) —
renormalized once, adds are warning-free, instance/repo diffs stay meaningful.
USER EDITOR SESSION (Dec 28 22:4x–23:44) recovered INTO the repo: new level
x1 (40x40 Dungeon-kit sandbox + PAINTED GROUND groundLayers lake/ice + heather
moor textures!), all scenes re-serialized CRLF, Corvin's check-option gained
an editor-emitted `else { end; }` (no-op orphan → E3) — stripped, texts kept.
The editor's save re-digitizes all-digit rows EVERY time (E14 census: 56 int
rows across Scroll/Smithy/Temple = floors plates '0'*sx, wall borders
'0'*sx, kit borders '1'*sx — all reconstructed via repunit/zfill rules).
WORKFLOW GOING FORWARD: instance = the user's authoring surface; after each
editor save run the census+repair, validate, deploy back; the builder only
regenerates non-user-edited scenes. x1's groundLayers dict shape (texture +
rows) = GROUND-PAINTING grammar now proven by the editor's own output —
city ground painting (market cobbles, temple floors, garden greens) can be
authored/parsed the same way. Editor level-properties discovered: Auto Spawns
(Top Open) + Show Open Areas, Lighting/Atmosphere presets, per-level Audio,
Battlemap export (the grid PNG source).

## L41 — ground painting grammar applied + city gets its first paint
groundLayers (x1-grammar, 100% editor-proven): rows of (2*G+1) letters per
corner; '.' untouched, a..z texture blend, z = full (the brush feathering in
x1 shows radial fades 'z'→'a'). Painter: tools/gen_galath_city paint_ground
(region list → z-block corners over the crossing's 257x257 grid); first coat:
tiling_heather_01b_moor on the west manor garden, eastern gardens compound +
terrace pocket park (2,472 corners = 3.7%). Dead field removed: softRoof
(the editor strips it; roofs come from floor-plates/wall-shading, not the
schema). VALIDATOR all-0. PAINT TEXTURE palette (tool 6) = the live texture
catalog — next screenshot request for cobbles/plaza/temple-stone names;
district painting then expands in one pass. Sculpt Ground (tool 8) = the
terrain corner-grid heightfield for the temple mound (T2-pending).
ground: x1 groundLayers + user screenshots of the level editor toolset.

## L42 — the dev-32 town: the city drops to 32x32 for the iterate loop
User call: 128 is too unwieldy for dev. galath_layout REWRITTEN as a
mirror-symmetric 32: ring with 2-wide gate gaps (avenue mouths N/S + east
street), avenue x15..16 + street y15..16 full length, lanes x13..14/17..18 +
y13..14/17..18, four compound rings (apoth/scroll NW/NE rows 3..12, smithy/
temple SW/SE rows 19..28 — south half = exact mirror of the north) with
2-wide door bays on mirror-safe facade rows (12 north / 19 south). EVERY
spawn lands on both-frame-open ground (rows 15/16 are self-mirror; lanes/
street/avenue are open in both frames). Builder: flipCity=L.G-1, SHOPS carry
(bay_x, facade_row), slum warning encounters dropped (dev city), scenes list
PRESERVES editor-added levels (x1) via old-scene merge. gen REWRITTEN clean
(150 lines: Grid/build_city/PropPlacer(fixed mirror L.G-1)/scene; glob'd BOOK
path). Validator: all books 0 errors, Galath now 1 warning (the dev-kit note).
Interiors untouched (Scroll/Smithy/Temple/Apoth + user sandbox x1).
Deployed, instance identical. The 128-city lives in git history; the layout
contract keys stay stable so v8 painting/props plug back in when named.

## L43 — ROOFS SHIP: floor-plates at storeys over raised house walls
The building pattern, finally, all in layers we own: inside each shop
compound the generator now draws a HOUSE — a wall ring raised to 2 storeys
(floors digit '1' on wall cells) with a 2-wide door aligned to the compound
bay, and ROOF PLATES: floors digit '1' on every interior cell, meeting the
raised wall tops exactly. The temple house is 3 storeys ('2' walls + '2'
plates). Crossing: 380 floored cells (90 storey-1 plates + 30 storey-3
cells over 4 houses). Test visible in the EDITOR's 3D view immediately —
no boot needed. If plates render as roofs → the building pattern is proven
and extensible (multiple houses per yard, room walls, temple mounds next).
gen build_city rewritten clean (floors created BEFORE the house pass — the
NameError sequencing bug that ate the first attempt).

## L44 — the stores go ENGINE-AUTHORED: shop steps ride shipped scenes
User: "they are props... with an interaction point that leads a special store
level unique per store." Delivered: the four door markers (interaction points)
on the sealed-compound street map now advance into UNIQUE SHIPPED SCENES —
engine-authored interiors with real roofs/furniture/torchlight:
  Apothecary -> C01_08_EmeraldTavern_Night (dim night parlour)
  Scroll Emporium -> C01_02_EmeraldTavern (warm great hall)
  Smithy -> C99_01_BasicTutorial (the keep's forge halls)
  Temple -> C01_09_Hotenow_10 (the stone undercroft)
Hero drops + 2x2Exit return markers reuse the community campaigns' PROVEN
on-scene coordinates (Fort_Bab_1/Greek); the smithy's exit (30,10) is the one
unproven probe. Streets flow unchanged (flags, chain-gated doors, porch
drops). COMPOUNDS SEALED: no door gaps — markers stand on the street frontage
(rows 15/16, the self-mirror band: footprints identical in both frames).
The custom interiors (Apothocary/Scroll/Smithy/Temple levels) remain in the
book, unreferenced (preserved for a props round). The four custom 2x2Exit
counters... interior counter pieces (5..10) sit unspawned (their popups
survive in files) — resurrect by spawning them on the shipped scenes once
their coords are learned in-editor. Validator: all books 0 errors.
ground: Fort_Bab_1/Greek step tables (harvested placement data); user verdicts.

## L45 — shipped-scene probe cycle 1: the smithy exit's first relocation
Panel: exactly 1 problem = the predicted probe, piece 2x2Exit on C99
BasicTutorial at (30,10) ("doesn't fit / blocked Tile") — the ONLY blind
coordinate in the shipped-scene wiring; everything else validated clean.
Relocated to (29,7): a 2x2 whose cells are 3/4 hero-proven (29,7),(30,7),
(29,8) + single unknown (30,8); marker-over-hero overlap is long-proven
legal in our own shop interiors. Linter boundary restated: shipped-scene
steps have no walkmap mod-side (geometry lives in engine bundles), so their
spawns are bounds-checked only via observed extent windows — panel rows
remain the oracle for tile-level corrections there. If (30,8) also blocks,
next candidate = the second proven C99 cluster (18..19 x 20..23, foot
(18,22), 2/4 proven).

## L46 — community books enter the repo; the linter reads them
User's downloaded maps (Dungeon_Master_Class 19 steps/18 levels; Ruine_
Drachenstein_German 5 steps; installed instance-side Dec 29) are now REPO
books too. Linter hardened through them:
1. terrain layer: rows are TWO-char DV tokens per corner — rows=2·sizeY+1,
chars=2·(2·sizeX+1) (DMC 40×40: 81×162 — verified). exp_chars was 2·exp_rows
(same value on square boards only) — now sizeX-based; and int terrain rows
(E14 class) no longer crash: lossless (str(int)==162) → note — DMC ships 77
such rows and plays; truncated → error.
2. E14 severity split: int floors/walls rows re-stringify losslessly (e.g.
"4040…40"×81) → note; truncated (leading-zero rows eaten: 17/40, 19/40,
22/40 in Foyer/Six_Doors/Treasures) → error = REAL data damage in the
shipped artifact (same catastrophe our ScrollEmporium/Smithy/Temple took in
Dec 28; community authors shipped with it).
3. board-dims precedence bug fixed; encounter .enc = DSL not YAML for
community books; grid-loop message now names the layer; grid-loop skips
E14-classified rows (no double errors).
4. Piece catalog extended by SHIPPED-BOOK provenance (same class as
2x2Exit/Fort Bab): 1x1Exit(!), RatsNest, OilBarrel, MimicActive,
GuardianOfFaith, MimicIdle?, Bear, Troll, HelmedHorror, GoblinFighter,
Hobgoblin*, PoisonMushroom, PotionRack, PileOfBones_{Mage,Archer},
Kobold*, SkeletonMage, Barricade, AcidProp, VortexProp. Metadata does NOT
carry piece names (strings grep: none) — community books are the catalog.
Verdicts: our books all 0 errors; DMC 789 errors/119 notes, Ruine 122/21 —
the mirrored panel debt of files the community authors shipped with
(unresolved-else, no-name events ×198, missing piece decls, footprint rows,
truncated floors). NOT repair targets (byte-fidelity reference). When user
opens these books in the editor, panel badge vs our counts = the mirror
test; panel rows refine the rules as always.
