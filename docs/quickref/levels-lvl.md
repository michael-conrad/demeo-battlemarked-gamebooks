# user-built levels (.lvl) — format quickref (evidence tier: corpus×2 + community reference corpus + loader strings)

GUI-built editor scenes land as **`levels/<Name>.lvl`** inside the campaign folder and are
declared in campaign.yaml's `scenes:` block. First observed from an editor save
(campaign Galath_Gallahads_Adventures, revision 1, 2026-12-24); the committed
community reference books (Dungeon_Master_Class — 18 levels; Ruine_Drachenstein_German
— 4 levels, all 40×40) plus their loader rejection strings decode the remaining
layers. This repo's generated levels are probe-only, never reference evidence.

## Manifest wiring

```yaml
scenes:
- version: 13          # must be <= the build's scene-format version
  file: levels/Apothocary.lvl
  sizeX: 40            # must match the file's sizeX/sizeY
  sizeY: 40
```

- **Step → user-scene wiring (ANSWERED)**: `level: custom/<SceneName>`. Ground truth from an
  editor-wired save (revision 2): TownshipSquare_1 → `level: custom/GalathCrossing`,
  ApothecaryShop → `level: custom/Apothocary`. The bare name (`level: Apothocary`) fails
  validation ("There is no Level called …") — the `custom/` prefix is required. Engine
  levels keep using `LevelDefinition_*` in the same field; both forms coexist in one task list.
- The editor re-serializes campaign.yaml on save: per-step `.enc` split
  (`encounters/scenario_1.<StepId>.enc`), unquoting of `piece: "2x2Exit"`,
  `lastEditedBy`(+Signature)/`revision` refresh. Content is preserved losslessly.

## .lvl format

```yaml
version: 13
name: Apothocary          # display name; scene referenced by this name
kits:                     # environment kit selection (WALLS require >=1 kit)
- PlebTowerOfTwilight
- PlebDungeon
- PlebYthryn
ground:
  texture: grass_02b      # ground texture id
sizeX: 40
sizeY: 40
floors:                   # sizeY rows × sizeX chars ('.' = none). Digit semantics:
- '....'                  #   on a WALL cell = wall height in storeys ('0'=1 storey,
                          #   '2'=3 storeys); on an OPEN cell = floor/roof plate;
                          #   no digit = fence-height. [community corpus + editor]
walls:                    # wall-piece grid; glyphs below
- '....'
wallKits:                 # per-wall-cell kit index (digit = kits[i]); parity with walls;
- '....'                  # OPTIONAL — absent means kit 0 [Dooleys corpus]
wallKitsAbove:            # storey-keyed upper wall layers: [{storey: N, rows: [...]}]
                          # — parses, but our wall glyphs are UNKNOWN CELLS there
                          # ("unknown cell '0'" — KitProbe_1 load failure); glyph
                          # alphabet undecoded; roofs come from floors plates
terrain:                  # corner-grid heightfield: 2*sizeY+1 rows of 2*(2*sizeX+1)
- '..................'    # chars — one two-char pair per corner: dv(a) whole storeys
                          # + dv(b)/20 fraction ('0'-'9'=0..9, 'a'-'j'=10..19);
                          # '..' = flat. Rendering: smooth mounds textured with
                          # the GROUND texture (PeakRoof probe). '90' (9 storeys)
                          # rejected "unknown height" — cap consistent with the
                          # floors 0..8 storey range [probe: PeakRoof verdicts]
groundLayers:             # ground painting: [{rows: (2*sizeY+1)-per-corner masks,
- {rows: [...], texture: tiling_heather_01b_moor}]   # texture: <path texture>}]
                          # Paint covers FLAT ground AND terrain-mound surfaces
                          # (PeakRoof verdict). Texture names must be corpus-live:
                          # flagstones / grass_04_flagstones fell back silently
                          # to the base ground on mounds (PeakRoof probe).
marks:                    # terrain-brush bookkeeping grid, 'x' = painted cell [corpus]
prefabs:                  # reusable placed-object defs (ids are content hashes)
- id: 358f407ff7ff6494fa5544fb923f0b1e
  name: Wardrobe 01
  kind: prop              # prop | door | ladder | stairs (ladder/stairs: community corpus)
  x: 0                    # footprint origin (unobserved semantics)
  y: 0
  cells: ['xx']           # glyph rows; 'x' prop, 'w' wall, 'd' door-percived cells
  heights: ['1.92 1.92']  # meters per cell
- {id: bd26bcb01ff53054e895ec34b652857c, name: Tower Of Twilight Door2U 01,
   kind: door, spawn: door, piece: Door2U, cells: [wddw]}
placements:               # instances: {prefab: <id>, id: <uuid>, x, y, level: 0, turns: N}
- {prefab: 358f407ff7ff6494fa5544fb923f0b1e, x: 6, y: 33, level: 0, turns: 1}
spawnZones:               # editor auto-generates a 4x4-cell zone grid ("x y w h" per line)
- 1 1 4 4                 # feeds the AI-director/autoSpawns layer; optional in hand-authored files
```

- `turns` = rotation index (0-3); `level` = storey index.
- Door prefabs carry their own wall segments (`wddw`) — they splice a doorway into
  a wall line; `spawn: door, piece: Door2U` names the engine piece the engine spawns.
- The editor's writer emits **digit-only grid rows unquoted** (floors/walls/wallKits/
  terrain): they YAML-parse as ints on the next read. Full-width rows round-trip
  losslessly and the engine re-reads them (DMC ships 77 such terrain rows and plays);
  rows whose leading zeros were eaten are **truncated and unrecoverable** — re-deploy
  from the repo. `validate_book` E14 classifies both cases.

## Catalogs (from metadata strings)

- **Scene size — loader-enforced 3..128** (log-interpolated on a deliberate
  300x300 probe: "The Level can't be read: the size 300x300 is not between 3 and 128").
  Observed in the reference corpus: **40x40 exclusively** (DMC's 18 levels; Ruine's 4).
  This repo's own books exercise 16x16 (probes), 32x32 (dev board), 20x14/24x18/
  30x22 (generated interiors) — exercise evidence, not corpus proof.
- Storeys: floor level 0..8 (editor Floor Level slider; metadata "above storey 8"); wall
  height per stroke: Full/Half/Open (editor UI) — the walls-grid **digit glyph IS the
  height class**: `0` = Full, `1` = Half, `2` = Open; alpha glyphs are kit styles
  (`a` = hedge). Floors digits on wall cells raise the wall that many storeys; on
  open cells they paint floor/roof plates.
- Prefab kinds: `prop`, `door`, `ladder`, `stairs` (ladder/stairs: community corpus).
- Kits: `PlebDungeon`, `PlebDungeonMossy`, `PlebDungeonOfDeath`, `PlebFrostkeep`,
  `PlebHotenow`, `PlebTowerOfTwilight`, `PlebYthryn`.
- Ground textures (sample): `grass_01`, `grass_01d(_forest|_meadow)`, `grass_01e(_dungeon_mossy|_mossy_stone|_ruins)`,
  `grass_02`, `grass_02b(_meadow|_tundra)`, `grass_03_heather_blobs`, `grass_04(_flagstones|_highland|_marsh|_marsh_2|_moor|_moor_2)`,
  `dirt_*` (many), `dungeon_floor_*`, `stone`, `mud_*`, `flagstones`, `forest_grass_no_grid(_ruins?)`, `limbo_ground*`.
- Validation strings seen in metadata (semantics): row/height parity errors
  ("has {N} height rows but {M} cell rows", "its {grid} have {N} rows but the scene is {M} deep"),
  per-cell ground maps exist (`groundMaterials: … unknown cell '<c>'`), kit required
  for walls ("it names no kit, so its walls cannot be built"), version gates
  ("scene format {0}, this build reads {1}").

## Observed glyph semantics (corpus×1, partially decoded)

- walls glyph `'.'` = empty. Non-empty wall cells pair 1:1 with wallKits digit.
- One building line: glyphs `aaaaaa0000000aa00a0aa00000` with kits
  `00000011111111111111112222` — same glyph appears under different kits; digits
  0/1/2 are kit indexes, so glyph meaning is kit-relative. Per-kit alphabet
  **not yet decoded** (see ../open-questions.md).
- Placement coordinate frame (single-sample decode): walls rows are top-indexed;
  placements are **bottom-indexed** — `placement_y = (sizeY-1) − wall_row + interior_offset`
  (door +4, wardrobe +9 in the one observed building). x is shared with the wall grid.
  Decode confidence: moderate (fits both observed placements exactly); re-verify on
  the next editor-placed save.

## Campaign-piece placement on custom levels (the two-frame model)

Every campaign piece spawned on a custom scene obeys a two-frame discipline —
**our validated-tooling semantics mirroring the editor Problems panel (validator
E13, panel count 1:1)**, never engine-loader evidence:

- **Two frames**: the editor frame reads spawn coordinates directly against the
  .lvl grid (`walls[y][x]`); the game frame mirrors them (`walls[sizeY-1-y][x]`).
  A placement must be legal in both.
- **Medium-piece footprints**: a Medium piece covers `[y..y+1]×[x..x+1]` from its
  anchor — four cells, in both frames. (`2x2Exit` spans the same, E12.)
- **Rim blocking**: the board's outermost ring (row/col 0 and size-1) is
  force-unwalkable (`ForceOuterRingBlocking`) — any footprint cell on the rim is
  defective in both frames.
- **Severity split**: wall/rim/off-board cells where both frames agree = **error**
  (the editor's count, 1:1); single-frame disagreement = **warning/note** (game
  frame = runtime visual); heroSpawns are checked 1×1 (E9) under the same frames.
- **Self-mirror bands** (the middle two rows/cols) are both-frame-safe by
  construction — the dev-town's street band (rows 15/16) carries the doors,
  merchants and city life for exactly this reason.

## Visual decode via battlemap export (evidence: render×1 + authored-corpus roundtrip)

Battlemaps export to `Battlemaps/<CampaignFolder>/<SceneName>_<W>x<H>_Grid.png`
(observed: `GalathCrossing_128x128_Grid.png`, 4096×4096 ≈ 32 px/cell + ~8px margin).
Cross-referencing the render against the authored grid settles glyph visuals:

| glyph | kit | visual |
|---|---|---|
| `a` | 0 | **green hedge/fence** (thin line at cell's north edge) |
| `a`, `0` | 1 | **stone wall** blocks (kit 0 vs 1 differ; 0/1 both render) |
| `0` | 2 | **invisible** — renders as nothing (wall-hole/no-op) |

Practical consequences:
- glyph meaning is kit-relative (same `a` = hedge under kit 0, stone under kit 1);
- avoid kit-2 cells unless a deliberate invisible wall-hole is wanted — a cycle
  containing `kit:2` glyphs punches unintended holes in straight runs (observed in
  the first GalathCrossing render: 4 invisible gaps per 26-cell cycle);
- stone meshes render ~2–3 cells tall (3D height, southward bulge) — row/col mapping
  stays 1:1 but pixel bands extend beyond the cell's south edge;
- movement blocking is untested in-play: the editor exposes a separate per-cell
  "Block Walking" layer, so walls alone may or may not stop pieces — verify by
  walking into one; the no-walk layer is the guaranteed control.
