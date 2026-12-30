# Session 2026-12-30 — lesson catalog

*(Numbering continues from session-2026-12-24, which ended at L46.)*

## L47 — dev-32 shipped without its own documented storefronts (contract drift)
The layout contract (galath_layout docstring + L42/L43 intent) claimed "2-wide
door bays on facades" and house doors "aligned to the compound bay" — but the
dev-32 generator's `rect()` draws solid rings, so the facades shipped as
unbroken walls with the boulder door markers standing on the street in front
of blank stone. User verdict: "the map does not show store fronts or look
like buildings." Fix: cut the 2-wide facade mouths (rows 12/19 at the door
bays) + matching house doors (rows 9/22) — physical mouths of the exact class
the gate-mouth fix established; the shop interaction stays marker-carried.
Rule: when a generator re-ships a "documented" feature, diff the artifact
against the contract text, not just the validator.
ground: this session's board dump vs galath_layout.py text; user verdict.

## L48 — roof plates render with the GROUND texture (grass roofs root cause)
User verdict: "one has grass floating in the air as the roof." Mechanism: the
floors digit on an OPEN cell (roof/ceiling plate) renders with the level's
ground texture — grass_02b ground → grass slabs floating over the houses
(most visible on the 3-storey temple). The fix lever is the ground texture:
the town ground moved to `stone_ground_moss_aitw` (corpus-proven pairing —
DMC Level_2 ships it under 898 open-cell plate cells), giving stone roofs +
a paved-town ground in one field. Textures are one-field flippable if the
user wants a different stone. ground: user verdict + DMC corpus pairing.

## L49 — wallKitsAbove, our authored shape, FAILS THE LOADER (verdict)
KitProbe_1's load failure was the verdict itself — loader string:
"wallKitsAbove storey 1: row 24 column 16: unknown cell '0'" — the layer
parses (`[{storey: N, rows: [...]}]` is accepted) but our wall glyph '0' is an
UNKNOWN CELL in that layer's alphabet, so every authored row rejects. The
layer's real glyph alphabet is undecoded; upper-storey roof/facade walls via
wallKitsAbove are retired for us (verdict stands in this lesson +
levels-lvl.md). The probe rows were removed so the rest of the board (7 kit
swatches, storey ladders) loads for the kit verdict.
ground: KitProbe_1 not-loading lines in Player.log + retirement diff.

## L50 — roof mechanisms for user levels, ranked by evidence
1. **Terrain-corner sculpted peaks** — the terrain heightfield is pure per-corner
   height data (base-20 pairs, 0..399): a pyramid profile needs NO piece names,
   so it is immune to the prop-name aging that killed the furniture pass. Render
   behavior still UNVERIFIED (T2 pending since L21) and the unit scale is
   unknown → PeakRoof probe (TerrainProbe_1) ships bare/ringed pyramids for the
   one-boot verdict. VERDICT (2026-12-30 editor boots): terrain RENDERS —
    smooth, ground-textured mounds (a grass pillar towered above a 1-storey
    ring). Height decode: pair = dv(a) whole storeys + dv(b)/20 fraction;
    3.0/4.5/6.0 parse, 9.0 ('90') rejects "unknown height" — cap consistent
    with the floors 0..8 storey range. Re-aimed at roof-look profiles (crests
    2 storeys above the rings) for the roof verdict.
   ROOF TEXTURES (2026-12-30 editor round, screenshot-driven): groundLayers
   paint reaches mound tops AND the flats around them. Corpus-live textures
   bind on mounds: stone_ground_moss_aitw (dark slate — best roof look, flat
   crest), wood_tiling_planks (wood shingles), tiling_stone_01a (grey stone
   tiles), dirt_01_mud (dirt mound, not a roof). flagstones /
   grass_04_flagstones fell back to grass (green blends or unsupported).
   Profiles: edge meeting the wall top + low plateau crest reads as a cottage
   roof; tall pointy crests read as spires/tents; the bare cone reads as a
   hill (grass = correct for hills).
2. **Stairs prefabs as sloped roofs** — corpus-proven grammar: `Dungeon Stair2U 02`
   carries per-cell heights (0.57→2.25 gradient, with within-row variation
   `2.25 2 2 2.25`), so a custom heightfield can express a gable/pyramid. VERDICT
   (2026-12-30 editor boot): DEAD NAME — the board carries exactly ⚠1 (the L36
   one-warning-per-dead-name pattern) and no stairs mesh renders; consistent
   with the L38 live census (no stairs in Points & Objects). Prefab removed
   from the probe; mechanism retired unless a live stairs-like piece appears.
3. **Floor plates** — shipped mechanism, texture-bound to the ground (L48).
ground: corpus prefab dumps; TerrainProbe PeakRoof scene authored this session;
editor screenshot verdicts (Terrain Probes tab, ⚠1 badge on the PeakRoof step).

## L51 — probe generators must preserve the book guid
gen_kitprobe.py minted a fresh `uuid4()` guid on every regeneration — the book
identity churned on a content-only change (and would re-key the instance). Fixed
to read the existing campaign.yaml's guid when present (same pattern
build_galath_campaign.py already uses). Rule: any generator that rewrites a
book's campaign.yaml preserves guid (and revision churn is editor-only).
ground: this session's KitProbe regeneration diff.

## L52 — probe spawns obey the two-frame rule like any other placement
PeakRoof's first spawn attempt put heroSpawns/exit at (17..18, 9..12) — open in
the editor frame but mirrored onto the P3 ring's east wall in the game frame
(`y' = sizeY-1-y`). E9/E12 caught all four errors exactly; relocated to the
both-frames-open strip west of the rings (cols 6..7). The two-frame discipline
(E13 model) applies to probe boards as much as to the town.
ground: validator error transcript before/after the relocation.

## L53 — the LEVEL editor decodes (in-editor session with screenshots)
Edit Level view (live, screenshot-driven): Build tool palette = Select(1),
Draw Walls(2), Erase(3), Place Objects(4), Floor(5), Paint Texture(6),
Fill(7), Sculpt Ground(8), Block Walking(9) — plus the **Floor Level slider
(0..8)**: every Ground tool applies AT that storey ("starting a ground above
other things" — the user's discovery). Piece placements carry the same field
(`level:` = storey). The serialized level-level key is **groundElevation**
(camelCase, with GROUND_ELEVATION_NOT_SET in the il2cpp strings) — absent
from every corpus .lvl because the sentinel default ships unset.
Properties → General: Name, File Name, Ground Texture (dropdown), Auto Spawns
("Too Open" + "Auto Spawns bring enemies in where the Heroes can't see
them"), Used By, Lighting/Atmosphere presets, Audio, Battlemap export.
ASSETS PANEL (LEVEL editor): Walls / **Doorways / Stairs / Ladders** / Props /
Decorations tabs — the L38 "no doors/stairs" verdict was the CAMPAIGN-editor
census; the level-editor library HAS them. Live-name harvest path: drag one
Doorway + one Stairs in the editor, SAVE, absorb (standing rule), decode the
re-serialized prefabs. Editor churn: "Reload Changed Files" button flags
on-disk deploys as reloadable while unsaved editor changes exist.
ground: this session's editor screenshots + metadata strings grep
(groundElevation, GroundLevel, FloorLevelAt, BaseLevel, StartLevel).

## L54 — the resave round-trip (editor save absorbed, repaired, deployed back)
User saved the level editor mid-session; absorb wholesale per the standing
rule. Verdicts: (a) groundLayers masks round-trip CORNER-EXACT (z-masks byte-
equivalent), plus a user-painted mud blob (live texture mud_01_mud_2 from the
Paint Texture picker — new live-name evidence); (b) the terrain writer DROPS
zero-height corners ('00' -> '..') — shape-equivalent; (c) **groundElevation
does NOT round-trip** — the editor's writer omits the key on save (loader
acceptance still unverified; treat as editor/engine-internal until a load
probe says otherwise); (d) the known E14 digit-row mangle + int displayNames
hit the untouched probe boards (repaired from repo per procedure); (e) .enc
comment-offset churn is canonical-form-only (kept). Staleness check: the
absorbed terrain matched HEAD exactly for every mound — the editor session
had reloaded the deployed files (the "Reload Changed Files" flow works);
remaining risk: an editor tab holding a STALE board (e.g. the Galath tab open
since before the roof deploys) clobbers repo content on save — reload the
changed files per tab before editing.
ground: instance diff of the 01:26 save + HEAD comparison.

## L55 — LIVE library harvest + the wallKitsAbove alphabet (resave #2)
The dev drew in the level editor and saved again; the editor's own writer
delivered the LIVE names the campaign-editor census (L38) could not see:
- **`Ythryn Door1U 01`** — kind: door, spawn: door, piece: **Door1U**,
  cells ['wdw'] — a real DOOR in the current build. The Doorways tab is
  alive; per-kit Doorway families ("<kit> Door1U/2U 01") are the harvest
  target for the storefront doors.
- **`Piece Ladder To T`** — ladder, spawn: static, piece: LadderDefault.
- **`Carved Stone 05a/05b`** (prop, cells ['xx'], heights 3.02) and
  **`Dungeon Wall 1URuined 01b`** (prop, cells ['w']) — wall/ruin dressing
  pieces the user built a test line with.
- wallKitsAbove DECODE (overturns the L49 "dead mechanism" call): rows are a
  CELL grid per storey; glyph '1' marks the upper-storey wall style at cells
  the user raised with the Floor Level slider (storeys 1..8, same footprint
  → eight layers). Our KitProbe failure ("unknown cell '0'") = wrong glyph,
  wrong axis. The walls grid keeps ground-storey wall glyphs ('0'; the Draw
  Walls tool itself paints glyph '8' — a wall STYLE digit under the kit).
- Door placement does NOT cut the walls grid (the door overlays it); the
  corpus's wall gaps at door cells were hand-cut by those authors.
- placements.id is OPTIONAL (the editor wrote stone placements without ids;
  door/ladder carry ids).
- The second save re-mangled T1/T2 (stale editor memory of pre-absorb state)
  while writing fresh PeakRoof content — the absorb-repair-from-repo step is
  PER SAVE, not once; untouched boards must be restored every time.
ground: instance diff of the 01:32 save; prefab/placements dumps.

## L56 — the door-splice probe rides the dev's wall line
Dev's row-11 wall (cols 6..10, glyph '8') = the splice bed for
"Dungeon Doorway2U 01" (kind: door, spawn: door, piece: Door2U, cells
['wddw']) placed at (7,11): w at 7/10 sits on existing wall glyphs, d at
8/9 on open cells. One boot verdicts the live name family for the town's
storefront doors. The town's four 2-wide facade mouths are the exact
wddw shape.
ground: this session's probe edit.

## L57 — resave #3: stale-session drop + more live names
The dev's third save (revision 4) came WITHOUT a reload of my in-flight
deploy, so the editor wrote around it: the Dungeon Doorway2U 01 probe vanished
(prefab + placement dropped wholesale). Absorb-repair cycle recovered it; the
door probe was re-placed onto the wall line as it NOW stands (cols 1..5 of row
11 — the user's edits move their own walls between saves). New live names:
**Wooden Windmill 01** (prop, 'x' cell, h 2.21) and **Dock Wall Corner 1u 01**
(prop, ['ww','ww'], heights 6m — a tall dock-wall piece; the "ground above
other things" dressing). Standing workflow correction: deployed probes only
survive the editor if it reloads changed files BEFORE the next save; otherwise
re-arm after the absorb, every save.
ground: instance diff of the 01:35 save; prefab dumps.

## L58 — the door verdict + the wallKitsAbove loader verdict (screenshot-driven)
Editor Problems panel, verbatim: **"This Level uses 'Dungeon Doorway2U 01',
which is no longer in the game. You can't see it, but the Tiles it covers
still behave the same."** — the Dooleys corpus Doorway2U name is DEAD in the
current build (L36 pattern), while the editor-picked `Ythryn Door1U 01`
alongside it raised NO warning → the strict rule (L36/L46 restated): only
editor-harvested names ship; corpus-derived names are candidates to probe.
wallKitsAbove FINAL VERDICT (for now): the editor's own writer emits upper-
storey layers the LOADER rejects ("unknown cell '1'" ×8 storeys, 8 blocking
errors) — our '0' failed too; the layer's true alphabet is undecoded and the
mechanism stays retired (layers stripped; editor-built upper storeys cannot
ship until decoded). DOOR PLACEMENT FRAME decoded from 21 corpus ground-
storey door placements (Dragon_Castle/Wald/Dungeon): placements are FILE-
frame — the d cells sit on open (cut) cells in file coordinates in every
discriminating sample; the flipped frame always puts holes on walls. The
town now carries 8 door placements (2 per mouth, file-frame) with the live
Ythryn Door1U piece. ground: this session's editor screenshot + corpus
placement cross-reference.

## L59 — no door survives the loader (yet) — the batch probe
Galath's Problems panel (5 per-step warnings): **`Ythryn Door1U 01` is ALSO
loader-dead** — the level-editor picker name does not resolve at load. The
earlier probe panel was scrolled below the fold and the warning was missed
(screenshot-reading discipline: check the WHOLE panel). Both door-name
families are dead so far (corpus "Doorway2U" + picker "Door1U"). Galath's
doors stripped (warnings cleared); a 12-name batch probe is placed on
PeakRoof rows 12-13 — one boot flags the dead (per-name warnings) and shows
the live: Ythryn/Dungeon Doorway1U+2U, Dungeon Door1U/2U, Frost Keep
Doorway1U/Door2U, Dungeon Mossy Doorway1U, Hotenow Doorway2U, Tower Of
Twilight Door2U, Dungeon Of Death Doorway1U/2U. Also decoded off this
round's screenshot: the dead-name warning fires PER STEP for one level+name
(5 steps = 5 rows). Properties General "X/36" readout still undecoded.
ground: Galath editor screenshot; door probes deployed.

## L60 — plate roofs CONFIRMED + paint reach (screenshot verdict, reload 1:45:54)
Galath tab after Reload Changed Files, Problems panel: "No problems. This
Campaign is ready to play." The building roofs render as FLAT SLABS hovering
one storey up (dark parallelograms from perspective — NOT ground-patched
hills), exactly the editor Floor-tool mechanism the dev identified. Paint
reach A/B verdict: groundLayers DOES colour storey plates — the smithy's
plates render cobble-tiling (tiling_stone_01a), the apoth's render grey-moss
(stone_ground_moss_aitw), the unpainted scroll/temple render plain dark.
All four roofs now painted. Also: KitProbe_1 was silently not-loading
(Player.log "not-loading ... wallKitsAbove storey 1: unknown cell '0'") —
stale probe layers from earlier experiments; stripped from the instance,
✓0 after. verify_campaigns grep for 'not-loading' is now a standing check.
ground: editor screenshot + Player.log.

## L61 — sloped plate roofs verified (screenshot, Galath ✓0)
The stepped-slope build renders as real roofs: eaves plate '1' flush with
the facade wall, mid-band plates '2' a step up, inner 2-storey side walls
under the first step (dev's "slope the floating roofs + walls under them"
directive, implemented as discrete storey-height steps). groundLayers paint
FOLLOWS the slope (paint masks are footprint-wide; textures visibly band by
plate height: cobble bands vs offset darker mid-band). wood_tiling_planks on
the scroll shop reads unambiguously as wooden roof planks — a strong default
for houses. Temple ('2'/'3' storeys) renders tallest. PROCESS: the agent
must screenshot + READ the display continuously unprompted — the user is
not the screenshot app.
ground: editor screenshot 2026-12-30.

## L62 — floating-floor ROOT CAUSE + the flush build that works (screenshot 1:50:59)
ROOT CAUSE of "no buildings, just floating floors": the floors digit lifts
PLATES ONLY — it does not raise wall heights (grid walls render 1 storey
regardless; the corpus's multi-storey wall+floors pairs such as Dragon_
Castle's '2'-walls-with-'2'-floors tower ride on wallKitsAbove, which the
loader rejects — so tall grid walls are simply unavailable). Builds that
floated: plates '1' over '1' walls, eaves/ridge steps, solid mass with
raised bands. THE WORKING BUILD: '0' walls + '0' plates — roof slabs sit
FLUSH on 1-storey wall tops; verified on screen as solid stone buildings
with brick faces on all sides and attached flat roofs. A building looks
like a building when roof = wall-top plate. Tall-storey ambitions need
either wallKitsAbove decoded or prefab wall pieces (Dock Wall Corner 1u 01,
6 m tall, is a known live candidate).
ground: editor screenshot + corpus wall/floors pair census.

## L63 — peaked wooden gable roofs RENDER (screenshot verdict)
The gabled terrain roofs on the town render: straight slopes from a
1-storey eaves line to 2/2.25-storey ridges (apoth/scroll 40, smithy/
temple 45), vertical drop at eave rim + gable ends, all painted
wood_tiling_planks — visible on screen as sloped tan/brown roof surfaces
riding the solid wall masses. Lone-test-gable discriminator (no walls/
plates, SW grass) also rendered — terrain + pair encoding are sound; the
earlier "flat render" was a STALE FRAME (screenshot taken immediately
after deploy, before the editor's live reload completed — editor live-
reloads per the dev, but the frame lags). DISCIPLINE: after deploy, wait
for the reload to land before reading the screen; a second delayed shot
is the check. Roofs are now peaked + wooden per the dev's verdicts; ridge
height/pitch tuning is open if the mass reads low.
ground: editor screenshots (immediate vs +12s), generator diff, Player.log.

## L64 — THE ROOF CONCEPT (dev-decoded): terrain CANNOT make roofs
Dev: "that is sculpted into a peaked form." Terrain is SCULPTED geometry:
even a triangular profile renders smoothed/rounded — no crisp planar
faces, no sharp ridge, no overhang silhouette. A roof is architectural
geometry; the terrain system and plates cannot express it. CONSEQUENCE:
peaked roofs come only from real roof PIECES in the game's asset set
(editor-picker harvested, per the live-name rule). Terrain roofs
(sculpted triangles) and inset "slopes" are retired; the town reverted to
the verified building state: solid wall masses + flat roofs flush at the
wall top, per-building groundLayers paint. The lone test gable and the
PeakRoof gable prisms were sculpture probes, not roof probes — their
verdict is now read correctly: shapes render, but they will always read
sculpted, never architectural.
ground: editor screenshots + dev verdict.

