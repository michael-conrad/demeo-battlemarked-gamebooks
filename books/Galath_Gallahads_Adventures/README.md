# Galath Gallahad's Adventures

This repo's generated dev-town book (register: `roadmap/books.yaml` →
`galath-gallahads-1`). **It is our artifact, not a reference corpus** — its fields
exercise the schema, they never prove engine behavior. Built by
`tools/gen_galath_city.py` (board) + `tools/galath_layout.py` (layout contract) +
`tools/build_galath_campaign.py` (campaign.yaml + encounters).

## Current structure (spec #9 merchant/gate/storefront pass)

One scenario (`scenario_1` — Galath's Crossing) with a 9-step circuit; the city
board is the generated **dev-32** (`custom/GalathCrossing`, 32×32, mirror-symmetric
layout). Shop interiors ride **shipped engine scenes**; the custom interiors
remain in `scenes:` but unreferenced (preserved for a props round).

```
CityStreets_1..5      custom/GalathCrossing (32×32)      street passes, spawns per porch
ApothFloor            LevelDefinition_C01_08_EmeraldTavern_Night   ← piece_1 door
ScrollFloor           LevelDefinition_C01_02_EmeraldTavern         ← piece_2 door
SmithyFloor           LevelDefinition_C99_01_BasicTutorial          ← piece_3 door
TempleFloor           LevelDefinition_C01_09_Hotenow_10            ← piece_4 door
```

- **Flow**: street door piece → popup → `goToNextStep()` → shop scene → `2x2Exit`
  marker (spawn-entry `interaction:` override) → back on the street. The three city
  gates are `2x2Exit` markers whose interactions `goToWorldMap()`.
- All steps are `friendlyArea: false` (hostile) — sidesteps the friendly-mode
  per-move hang (lessons L16).
- Flags gate canonical visit order (`*Visited`, `BlessingOfSelune/Tymora`).

## The dev-32 city map (`tools/gen_galath_city.py`, layout in `galath_layout.py`)

- Ring wall with three 2-wide gate mouths physically cut (north/south rows 0/31
  at x15..16, east col 31 at rows 15..16); the gate `2x2Exit` markers stand just
  inside the mouths. Avenue x15..16, street y15..16 (the self-mirror band —
  spawns there are both-frame-safe); lanes x13..14/17..18 + y13..14/17..18.
- Four shop-compound rings, each with a **2-wide storefront mouth cut in the
  facade** (rows 12/19 at the door bays) and the matching 2-wide door in the
  house wall behind it — the entrance sightline runs street → bay → yard →
  house door. Each mouth carries real door pieces: `Ythryn Door1U 01`
  (kind: door, piece: Door1U — harvested live from the editor's own save;
  the corpus name `Dungeon Doorway2U 01` is loader-dead). Shop entry stays
  marker-carried (the door piece popup), the same interaction-carried
  philosophy as the gates.
- Houses: SOLID 1-storey wall mass under the whole footprint with the roof
  plate flush at the wall top ('0' walls + '0' plates) — verified on screen
  as solid stone buildings (L62). The floors digit lifts plates ONLY; tall
  grid walls are unavailable (multi-storey wall pairs ride on the loader-
  rejected wallKitsAbove mechanism).
- **Roof paint is per-building via `groundLayers`** (L60 verdict: the paint
  reaches storey plates corner-exact) — apoth `stone_ground_moss_aitw`,
  scroll `wood_tiling_planks`, smithy `tiling_stone_01a`, temple
  `stone_ground_moss_aitw_mossy_stone`; ground stays `grass_02b`. Plate
  roofs verified on screen 2026-12-30; no terrain mounds in town (hills
  rejected), and the `wallKitsAbove` roof path is dead (loader rejects even
  the editor's own storey layers — KitProbe/PeakRoof verdicts). Tall
  storeys, if ever wanted, go via prefab wall pieces (Dock Wall Corner 1u 01,
  6 m, is the known live candidate).
- Prop dressing is parked behind `ENABLE_PROPS` until live prop names arrive
  from the editor's Assets tabs (lessons L37).

## City life

- Spawned on the street: the four door markers, the four shopfront merchants
  (below), Barrow, Corvin, the rogues and the city-life creatures. The only
  authored-but-unspawned pieces are the shrines (`piece_9` Moon Shrine,
  `piece_10` Coin Shrine) — temple-precinct content for Yara's twin-shrine
  round.
- `piece_13` Cutpurse (SkittishScrapper), `piece_14` Alley Thug (BuffingBrawler) —
  slum rogues; `piece_15` Market Loafer (FollowPlayer), `piece_16` Shy Vendor
  (**Skittish — a live probe of an unproven enum value, not evidence**),
  `piece_17` Temple Spirit, `piece_18` Alley Rat, `piece_19` Temple Warden.

## Shopfront merchants

Every CityStreets step spawns all four merchants on the street band, flanking
their shops' door bays (campaign coords; layout coords are `(x, 31−y)`):

| piece | merchant | campaign coords | sells / interaction |
|---|---|---|---|
| `piece_5` | Marla, Apothecary of Galath | (5, 16) | Potion of Healing (50 gold), Potion of Magic (75 gold) |
| `piece_11` | Brakka the Smith | (9, 15) | FrostJavelin (200 gold), upgrade chatter |
| `piece_6` | Vellum, Scrollwright | (21, 16) | FrostJavelin (75 gold) |
| `piece_8` | Custodian Yara, Keeper of the Twin Shrines | (21, 15) | flavour — twin-shrine guidance, no goods |

- **The frost bargain is written flavour, not a bug**: Vellum and Brakka sell
  the same FrostJavelin at 75 vs 200 gold, and Vellum's own text names it "the
  frost bargain" — the price gap is part of the joke. Declared, not repaired.
- Merchant popups bind per-piece (`pieces[].interactionFile`), so the street
  spawns need no new encounter files — pure spawn data of the class already
  proven by Barrow/Corvin (lessons L44).

## Wiring — the key learnings (all proven, not probe)

- Steps reference user scenes as `level: custom/<SceneName>` (bare names fail).
- **Spawn-entry interaction override**: `spawn.static.enemies: [{at: [x,y], piece:
  2x2Exit, interaction: LeaveCity, ...}]` binds a step-level encounter to a placed
  engine piece.
- Editor round-trip: encounter files split per-step (`encounters/scenario_N.<Step>.enc`)
  and per-piece (`encounters/pieces/<piece>.enc`); digit-only grid rows re-serialize
  unquoted (E14 — redeploy-from-repo repair).
- Format details: `docs/quickref/levels-lvl.md`; the encounter grammar is in
  `docs/quickref/encounters-dsl.md`.

## Notes / next steps

- Play-verify list: door-porch orientation, Cutpurse hostility assumptions, the
  Skittish vendor probe verdict, `2x2Exit` custom-interaction behavior, the
  gate/bay mouths in play.
- Pending verdicts (probe boards deployed): TerrainProbe PeakRoof — do sculpted
  terrain pyramids render, and do they read as peaked roofs (apex 20/30/40)?
  Is the corpus stairs piece (Dungeon Stair2U 02) alive, and does the mirrored
  gable read as a sloped roof? KitProbe — which of the 7 kits reads most like
  a house wall (PlebDungeon currently reads as "walls and rocks")?
- Parked rounds (kept): shrine spawns (Yara's twin-shrine round), interior
  counter spawns on the shipped scenes (needs in-editor coordinate harvest —
  lessons L44), prop dressing (blocked by the live library — lessons L37/L38),
  ground painting (groundLayers grammar is editor-proven, lessons L41), the
  128×128 township (git history).
- Interiors: Apothocary.lvl is the user's editor-authored save (do not regenerate);
  ScrollEmporium/Smithy/TempleOfTheGods are generated.
