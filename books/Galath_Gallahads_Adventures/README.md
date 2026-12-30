# Galath Gallahad's Adventures

This repo's generated dev-town book (register: `roadmap/books.yaml` →
`galath-gallahads-1`). **It is our artifact, not a reference corpus** — its fields
exercise the schema, they never prove engine behavior. Built by
`tools/gen_galath_city.py` (board) + `tools/galath_layout.py` (layout contract) +
`tools/build_galath_campaign.py` (campaign.yaml + encounters).

## Current structure (spec #7 era)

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

- Ring wall with 2-wide gate gaps (N/S avenues + east street); avenue x15..16,
  street y15..16 (the self-mirror band — spawns there are both-frame-safe); lanes
  x13..14/17..18 + y13..14/17..18; four shop-compound rings with 2-wide door bays.
- Houses: floor plates at storey height over raised wall rings (floors digit '1'
  walls + '1' plates; temple at '2'), per lessons L43.
- Ground painting via `groundLayers` (heather moor on the gardens) — editor-proven
  grammar (lessons L41). Prop dressing is parked behind `ENABLE_PROPS` until live
  prop names arrive from the editor's Assets tabs (lessons L37).

## City life

- `piece_13` Cutpurse (SkittishScrapper), `piece_14` Alley Thug (BuffingBrawler) —
  slum rogues; `piece_15` Market Loafer (FollowPlayer), `piece_16` Shy Vendor
  (**Skittish — a live probe of an unproven enum value, not evidence**),
  `piece_17` Temple Spirit, `piece_18` Alley Rat, `piece_19` Temple Warden.
- Counters (`piece_5..10`) sit unspawned — their popups survive in the piece files;
  resurrect by spawning them on the shipped scenes once their coords are learned
  in-editor (lessons L44).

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
  Skittish vendor probe verdict, `2x2Exit` custom-interaction behavior.
- The 128×128 township lives in git history; the layout contract keys stay stable
  so painting/props plug back in when named.
- Interiors: Apothocary.lvl is the user's editor-authored save (do not regenerate);
  ScrollEmporium/Smithy/TempleOfTheGods are generated.
