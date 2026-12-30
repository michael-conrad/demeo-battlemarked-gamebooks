"""Typed model of user-built levels (.lvl, version 13) — grids, prefabs, placements.

Evidence: docs/quickref/levels-lvl.md (corpus×2 + metadata validator strings +
battlemap render cross-check). Grids are top-indexed; placements are bottom-indexed
(placement_y = (sizeY-1) − wall_row + interior offset) with the render-decoded glyph
semantics: (a, kit0) hedge, kit-1 glyphs stone, kit-2 invisible.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import engine_vocab as V
from .campaign import _Problems

GRID_KEYS = ("floors", "walls", "wallKits")

# terrain (v7 decode, community corpus + loader errors): corner-grid heightfield,
# 2*sizeY+1 rows of 2 * (that row count) characters = (2*sizeY+1) two-char base-20
# pairs (value = dv(a)*20 + dv(b), dv: '0'-'9'=0..9, 'a'-'j'=10..19). Loader rules:
# "expected {2*sizeY+1} rows, got {n}" and "row {i} has {n} chars, expected {2*rows}".
TERRAIN_DV = {c: (ord(c) - 48 if c.isdigit() else ord(c) - 87)
              for c in "0123456789abcdefghij"}


@dataclass
class Prefab:
    id: str
    name: str
    kind: str               # "prop" | "door" | unobserved kinds tolerated with warning [corpus]
    x: int
    y: int
    cells: list[str] = field(default_factory=list)      # glyph rows: 'x' prop, 'w' wall, 'd' door
    heights: list[str] = field(default_factory=list)    # meters per cell
    spawn: str | None = None                # door pieces: spawn: door [corpus]
    piece: str | None = None                # engine piece id the door spawns [corpus: Door2U]


@dataclass
class Placement:
    prefab: str             # content-hash id of a prefabs: entry [corpus]
    x: int
    y: int
    level: int              # storey index [corpus: 0]
    turns: int              # rotation index 0-3 [corpus: 1]
    id: str | None = None   # instance uuid [corpus]


@dataclass
class Lvl:
    version: int
    name: str
    kits: list[str]
    groundTexture: str
    sizeX: int
    sizeY: int
    floors: list[str] = field(default_factory=list)
    walls: list[str] = field(default_factory=list)
    wallKits: list[str] = field(default_factory=list)
    prefabs: list[Prefab] = field(default_factory=list)
    placements: list[Placement] = field(default_factory=list)
    spawnZones: list[tuple[int, int, int, int]] = field(default_factory=list)
    extra_top_level: list[str] = field(default_factory=list)   # unmodeled fields seen


def parse_lvl(d: dict, path: str, probs: _Problems) -> Lvl:
    for key in ("version", "name", "kits", "ground", "sizeX", "sizeY"):
        if key not in d:
            probs.error(path, f"{key} is required")
    lvl = Lvl(
        version=int(d.get("version", 0)),
        name=d.get("name") or "",
        kits=list(d.get("kits") or []),
        groundTexture=(d.get("ground") or {}).get("texture") or "",
        sizeX=int(d.get("sizeX") or 0),
        sizeY=int(d.get("sizeY") or 0),
    )
    if lvl.version > V.SCENE_VERSION:
        probs.error(path, f"written in scene format {lvl.version}, this build reads {V.SCENE_VERSION}")
    # E14 [Galath instance Dec 28, proven by the editor's own re-save + the
    # Dungeon_Master_Class community book]: rows of floors/walls/wallKits that
    # consist of digits only re-serialize UNQUOTED by the editor's writer and
    # then YAML-parse as ints. Two severities: if the int re-stringifies to a
    # full-sizeX row (no leading zeros lost) the round-trip is LOSSLESS and
    # the engine re-reads it (DMC ships such rows and plays); if leading
    # zeros were eaten the row collapsed and its layout is unrecoverable
    # (ScrollEmporium/Smithy/Temple lost floors this way — re-deploy).
    seen_int_rows: set = set()
    for layer in ("floors", "walls", "wallKits"):
        for i, row in enumerate(d.get(layer) or []):
            if not isinstance(row, str):
                seen_int_rows.add((layer, i))
                s = str(row)
                if len(s) == lvl.sizeX:
                    probs.note(path, f"{layer}[{i}] is an unquoted digit row "
                                     "(lossless — re-stringifies to a full row; engine-tolerated)")
                else:
                    probs.error(path, f"{layer}[{i}] is a truncated YAML int row "
                                      f"(digit-only row; leading zeros eaten, "
                                      f"{len(s)}/{lvl.sizeX} chars — that row's plate "
                                      "layout is unrecoverable; re-deploy from repo)")
    if not (V.SCENE_MIN_SIZE <= lvl.sizeX <= V.SCENE_MAX_SIZE
            and V.SCENE_MIN_SIZE <= lvl.sizeY <= V.SCENE_MAX_SIZE):
        probs.error(path, f"the size {lvl.sizeX}x{lvl.sizeY} is not between "
                          f"{V.SCENE_MIN_SIZE} and {V.SCENE_MAX_SIZE}")
    if not lvl.kits and any(isinstance(r, str) and any(c != "." for c in r)
                            for r in d.get("walls") or []):
        probs.error(path, "it names no kit, so its walls cannot be built")
    for k in lvl.kits:
        if k not in V.KITS:
            probs.warn(path, f"unobserved kit {k!r}")
    if lvl.groundTexture and lvl.groundTexture not in V.GROUND_TEXTURES:
        probs.warn(path, f"ground texture {lvl.groundTexture!r} is not in the observed catalog")

    for key in GRID_KEYS:
        grid = d.get(key) or []
        if key == "wallKits" and not grid and d.get("walls"):
            continue    # wallKits optional [corpus: Dooleys — kit 0 implied]
        if len(grid) != lvl.sizeY:
            probs.error(path, f"its {key} have {len(grid)} rows but the scene is {lvl.sizeY} deep")
        for i, row in enumerate(grid):
            if (key, i) in seen_int_rows:
                continue    # already classified by the E14 digit-row rule
            if not isinstance(row, str) or len(row) != lvl.sizeX:
                probs.error(path, f"{key} row {i} is not {lvl.sizeX} characters long")
        setattr(lvl, key, [str(r) for r in grid])

    walls, kits = lvl.walls, lvl.wallKits
    for y, (wrow, krow) in enumerate(zip(walls, kits)):
        for x, (wc, kc) in enumerate(zip(wrow, krow)):
            if wc != "." and not kc.isdigit():
                probs.error(path, f"wall row {y} column {x}: {wc!r} has no kit index in wallKits")
            if wc == "." and kc != ".":
                probs.note(path, f"wallKits row {y} column {x}: kit {kc!r} under an empty wall cell")
    # E7 [TerrainProbe Problems panel]: a level with no floor plates and no
    # terrain gets 'This Piece doesn't fit / can't be walked on' for every
    # placed piece — the runtime walk layer needs a walkable surface.
    walls_present = any(c != "." for r in (d.get("walls") or []) if isinstance(r, str) for c in r)
    if (not walls_present
            and not any(isinstance(r, str) and any(c != "." for c in r)
                        for r in d.get("floors") or [])
            and not any(isinstance(r, str) and any(c not in "." for c in r)
                        for r in d.get("terrain") or [])):
        probs.error(path, "no walkable surface (no floor plates, no terrain) — "
                         "pre-placed pieces will be reported unwalkable")
    if any(wc != "." for r in walls for wc in r):
        # walls-char semantics [Dragon corpus + editor toolbar]: '0' Full,
        # '1' Half, '2' Open; alpha types are special styles ('a' = hedge,
        # seen in Dragon + our own decode). Kit axes are independent: a wall
        # cell's kit char selects the style kit, e.g. kit-2 = the third kit's
        # frame/arch style (the apothecary's 4-wide door frames).
        n_kit2 = sum(1 for wrow, krow in zip(walls, kits)
                     for wc, kc in zip(wrow, krow)
                     if wc != "." and kc == "2")
        if n_kit2:
            probs.note(path, f"{n_kit2} kit-2 (third-kit style) wall cells")
        for y, wrow in enumerate(walls):
            for x, wc in enumerate(wrow):
                if wc != "." and not (wc.isdigit() or wc.isalpha()):
                    probs.error(path, f"walls row {y} column {x}: unobserved "
                                      f"wall glyph {wc!r} (digit height class or alpha style)")

    # ---- terrain corner-grid (loader-proven rules, see header): rows =
    # 2·sizeY+1, each holding one two-char DV token per X-corner. Digit-only
    # rows re-serialize as unquoted ints exactly like floors (E14); the
    # shipped Dungeon_Master_Class book carries lossless int terrain rows and
    # plays, so classify by reconstructability and scan pairs on the
    # re-stringified row.
    terr = d.get("terrain")
    if terr is not None:
        exp_rows = 2 * lvl.sizeY + 1
        if len(terr) != exp_rows:
            probs.error(path, f"terrain: expected {exp_rows} rows, got {len(terr)}")
        exp_chars = 2 * (2 * lvl.sizeX + 1)
        for i, row in enumerate(terr):
            if isinstance(row, int):
                s = str(row)
                if len(s) == exp_chars:
                    probs.note(path, f"terrain row {i} is an unquoted digit row (lossless)")
                    row = s
                else:
                    probs.error(path, f"terrain row {i} is a truncated YAML int "
                                      f"({len(s)}/{exp_chars} chars) — original "
                                      "terrain pairs unrecoverable")
                    continue
            if len(row) != exp_chars:
                probs.error(path, f"terrain: row {i} has {len(row)} characters, "
                                  f"expected {exp_chars}")
        for row in terr:
            if isinstance(row, int):
                row = str(row)
            if not isinstance(row, str) or len(row) != exp_chars:
                continue
            for j in range(0, len(row), 2):
                if row[j:j+2] != ".." and any(
                        ch not in TERRAIN_DV for ch in row[j:j+2]):
                    probs.error(path, f"terrain: bad pair {row[j:j+2]!r} "
                                      "(charset 0-9 a-j, '..' = flat)")
    if d.get("marks") is not None:
        mkgrid = d["marks"]
        if len(mkgrid) != lvl.sizeY or any(
                not isinstance(r, str) or len(r) != lvl.sizeX for r in mkgrid):
            probs.error(path, f"marks: expected {lvl.sizeY} rows of {lvl.sizeX} 'x'/.' cells")
        elif any(c not in "x." for r in mkgrid for c in r):
            probs.error(path, "marks: only 'x' and '.' are observed")
    for i, layer in enumerate(d.get("groundLayers") or []):
        if not isinstance(layer, dict) or "rows" not in layer:
            probs.warn(path, f"groundLayers[{i}] is not a {{rows, texture}} layer")
            continue
        rows2 = layer["rows"]
        if len(rows2) != 2 * lvl.sizeY + 1 or any(
                not isinstance(r, str) or len(r) != 2 * lvl.sizeX + 1 for r in rows2):
            probs.error(path, f"groundLayers[{i}]: expected {2 * lvl.sizeY + 1} rows "
                              f"of {2 * lvl.sizeX + 1} characters")
    for i, above in enumerate(d.get("wallKitsAbove") or []):
        if not isinstance(above, dict) or "storey" not in above or "rows" not in above:
            probs.warn(path, f"wallKitsAbove[{i}] is not a {{storey, rows}} entry")
            continue
        rows2 = above["rows"]
        if len(rows2) != lvl.sizeY or any(
                not isinstance(r, str) or len(r) != lvl.sizeX for r in rows2):
            probs.error(path, f"wallKitsAbove[{i}] (storey {above['storey']}): expected "
                              f"{lvl.sizeY} rows of {lvl.sizeX} kit characters")
        if not 0 <= int(above.get("storey", 0)) < 9:
            probs.warn(path, f"wallKitsAbove[{i}] storey outside 0..8")
    # floors digits: wall height in storeys / floor plate level [corpus Dragon/Dooleys]
    for y, row in enumerate(lvl.floors):
        for x, c in enumerate(row):
            if c not in ".0123456789":
                probs.error(path, f"floors row {y} column {x}: unexpected digit {c!r}")

    for pr in d.get("prefabs") or []:
        pp = f"{path} prefab {pr.get('name') or '?'}"
        kind = pr.get("kind") or "prop"
        if kind not in ("prop", "door", "ladder", "stairs"):
            probs.warn(pp, f"unobserved prefab kind {kind!r}")
        if kind == "door" and not (pr.get("spawn") == "door" and pr.get("piece")):
            probs.warn(pp, "door prefab without spawn: door / piece: <engine piece>")
        heights = pr.get("heights")
        if heights is not None and len(pr.get("cells") or []) != len(heights):
            probs.warn(pp, f"has {len(pr.get('cells') or [])} cell rows but {len(heights)} height rows")
        lvl.prefabs.append(Prefab(
            id=pr.get("id") or "", name=pr.get("name") or "", kind=kind,
            x=int(pr.get("x", 0)), y=int(pr.get("y", 0)),
            cells=list(pr.get("cells") or []), heights=list(pr.get("heights") or []),
            spawn=pr.get("spawn"), piece=pr.get("piece")))

    prefab_ids = {pr.id for pr in lvl.prefabs}
    for pl in d.get("placements") or []:
        plp = f"{path} placement {pl.get('prefab', '')[:8]}"
        if pl.get("prefab") not in prefab_ids:
            probs.error(plp, "prefab id does not match any prefabs entry")
        x, y = int(pl.get("x", 0)), int(pl.get("y", 0))
        level = int(pl.get("level", 0))
        turns = int(pl.get("turns", 0))
        if not (0 <= x < lvl.sizeX and 0 <= y < lvl.sizeY):
            probs.error(plp, f"placement ({x}, {y}) is outside the {lvl.sizeX}x{lvl.sizeY} scene")
        if not 0 <= level < 9:
            probs.error(plp, f"storey {level} outside the editor's floor-level range 0..8")
        if not 0 <= turns <= 3:
            probs.error(plp, f"turns {turns} outside 0..3")
        lvl.placements.append(Placement(
            prefab=pl.get("prefab") or "", x=x, y=y, level=level, turns=turns,
            id=pl.get("id")))

    for i, z in enumerate(d.get("spawnZones") or []):
        parts = str(z).split()
        if len(parts) != 4 or not all(p.lstrip("-").isdigit() for p in parts):
            probs.error(path, f"spawnZones[{i}] is not 'x y w h': {z!r}")
            continue
        zx, zy, zw, zh = map(int, parts)
        if not (0 <= zx < lvl.sizeX and 0 <= zy < lvl.sizeY):
            probs.error(path, f"spawnZones[{i}] ({zx}, {zy}) outside the scene")
        lvl.spawnZones.append((zx, zy, zw, zh))

    for key in d:
        if key not in (GRID_KEYS + ("version", "name", "kits", "ground", "sizeX", "sizeY",
                                    "prefabs", "placements", "spawnZones", "terrain",
                                    "marks", "groundLayers", "wallKitsAbove",
                                    "atmosphere", "music", "lighting", "materials",
                                    "groundMaterials", "floorMaterials",
                                    "decorations", "convertedFromVersion")):
            lvl.extra_top_level.append(key)
            probs.note(path, f"unmodeled top-level field {key!r} tolerated")
    return lvl
