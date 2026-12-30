#!/usr/bin/env python3
"""Generate Galath's Crossing (dev-32) — compact mirror-symmetric town.

Board 32x32 (layout galath_layout L): ring wall with three 2-wide gate gaps,
four shop compounds each with a 2-wide facade mouth and matching house door.
Grassy ground (grass on hills/ground is correct); the houses carry TERRAIN
ROOF-MOUNDS — each mound starts at its wall-top storey height and rises to a
low plateau crest, painted per shop via groundLayers (stone slate / wood
planks / stone tiles / mossy stone — corpus-live textures from the PeakRoof
probe verdicts). One wall kit. Also regenerates the three generated interiors
(Apothocary is user-authored and left untouched). Prop dressing is parked
behind ENABLE_PROPS until the live prop names arrive from the editor's
Assets tabs.
"""
from pathlib import Path
import sys
import uuid

import yaml

sys_paths = Path(__file__).resolve().parent
sys.path.insert(0, str(sys_paths))
import galath_layout as L

BOOK = sorted((Path(__file__).resolve().parent.parent / "books").glob("Galath_Gall*"))[0]
STONE = ("0", "0")          # (walls glyph, wallKits digit) — kit 0 = PlebDungeon

ENABLE_PROPS = False        # v8-dev: stale-corpus prop names are dead in the
# current build; re-enable only with names read from the editor Assets tabs.

PROPS = {}                  # (dormant) name -> (cells, heights) table


class PropPlacer:
    """Guard-checked prop placements (dormant — see ENABLE_PROPS)."""

    def __init__(self, walls):
        self.walls = walls
        self.prefabs, self.placements, self.skipped = [], [], []

    def _footprints(self):
        """Cells covered by campaign-piece 2x2 footprints in BOTH placement
        frames (props would block them: 'Pre-placed piece stands on Tile')."""
        g = L.G - 1
        prot = set()

        def cell2x2(x, y):
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                prot.add((x + dx, y + dy))
                prot.add((x + dx, g - y - dy))      # mirrored frame
        for c in (L.APOTH, L.SCROLL, L.SMITHY, L.TEMPLE):
            cell2x2(c["marker"][0], c["marker"][1])  # door markers
        for _pid, at in L.MERCHANTS:
            cell2x2(*at)                             # shopfront merchants
        cell2x2(29, 16); cell2x2(15, 29); cell2x2(15, 2)   # gate exits
        cell2x2(17, 15)                             # Barrow
        cell2x2(13, 15)                             # fountain
        cell2x2(14, 14)                             # Corvin
        for at in [(13, 22), (17, 22), (13, 9), (13, 24),   # rogues
                   (17, 14), (14, 17), (26, 15), (25, 14)]:  # city life
            cell2x2(*at)
        return prot

    def place(self, key, x, y, turns=0):
        name, cells, heights = PROPS[key]
        w = len(cells[0]); h = len(cells)
        prot = self._footprints()
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if not (0 <= xx < len(self.walls[0]) and 0 <= yy < len(self.walls)) \
                        or self.walls[yy][xx] != "." \
                        or (xx, yy) in prot:
                    self.skipped.append((key, x, y))
                    return
        pid = uuid.uuid4().hex
        self.prefabs.append({"id": pid, "name": name, "kind": "prop",
                             "x": 0, "y": 0, "cells": ["".join(r) for r in cells],
                             "heights": heights})
        self.placements.append({"prefab": pid, "id": str(uuid.uuid4()),
                                "x": x, "y": y, "level": 0, "turns": turns})


class Grid:
    def __init__(self, size_x, size_y):
        self.walls = [["."] * size_x for _ in range(size_y)]
        self.kits = [["."] * size_x for _ in range(size_y)]

    def put(self, x, y, glyph, kit):
        self.walls[y][x] = glyph
        self.kits[y][x] = kit

    def rect(self, x0, y0, x1, y1, glyph, kit):
        for x in range(x0, x1 + 1):
            self.put(x, y0, glyph, kit); self.put(x, y1, glyph, kit)
        for y in range(y0, y1 + 1):
            self.put(x0, y, glyph, kit); self.put(x1, y, glyph, kit)

    def hline(self, x0, x1, y, glyph, kit, gaps=()):
        """Row run; `gaps` = (x, y) CELL PAIRS left uncut (never bare ints)."""
        for x in range(x0, x1 + 1):
            if (x, y) not in gaps:
                self.put(x, y, glyph, kit)

    def vline(self, x, y0, y1, glyph, kit, gaps=()):
        """Column run; `gaps` = (x, y) CELL PAIRS left uncut (never bare ints)."""
        for y in range(y0, y1 + 1):
            if (x, y) not in gaps:
                self.put(x, y, glyph, kit)

    def clear(self, x, y):
        self.walls[y][x] = "."
        self.kits[y][x] = "."

    def dump(self):
        return ["".join(r) for r in self.walls], ["".join(r) for r in self.kits]


def build_city():
    g = Grid(L.G, L.G)
    S = STONE
    floors = [["."] * L.G for _ in range(L.G)]
    nc = nr = 2 * L.G + 1
    terrain = [[".."] * nc for _ in range(nr)]
    paint = [["."] * nc for _ in range(nr)]
    DV = "0123456789abcdefghij"

    def put_height(cx, cy, v):
        """v = 20*storeys (terrain pair: dv(a) storeys + dv(b)/20 fraction)."""
        assert (v // 20) <= 8, "past the loader storey cap"
        terrain[cy][cx] = DV[v // 20] + DV[v % 20]

    # ring wall with 2-wide gate gaps (avenue mouths + east street mouth);
    # gaps = (x, y) cell pairs from the layout contract's GATE_COLS_ROWS
    g.hline(0, L.G - 1, 0, *S, gaps=L.GATE_COLS_ROWS["north"])
    g.hline(0, L.G - 1, L.G - 1, *S, gaps=L.GATE_COLS_ROWS["south"])
    g.vline(0, 1, L.G - 2, *S)
    g.vline(L.G - 1, 1, L.G - 2, *S, gaps=L.GATE_COLS_ROWS["east"])

    # four shop compounds: rings with 2-wide facade mouths (door markers outside)
    for c in (L.APOTH, L.SCROLL, L.SMITHY, L.TEMPLE):
        g.rect(c["x0"], c["y0"], c["x1"], c["y1"], *S)

    # ---- houses inside the yards: wall rings raised to 2 storeys ('1' on wall
    # cells) with TERRAIN ROOF-MOUNDS — the mound's lowest point sits at the
    # wall top (never sloping into the yard), rising to a low plateau crest
    # (+0.5 storey) over the interior. Each roof is painted its own corpus-live
    # texture via groundLayers (stone slate / wood planks / stone tiles /
    # mossy stone — PeakRoof probe verdicts). The temple stands a storey taller.
    # (cx, cy, hx0..hx1, hy0..hy1, wall_storeys, roof texture)
    houses = [
        (L.APOTH,  (5, 5, 10, 9),   "1", "stone_ground_moss_aitw"),
        (L.SCROLL, (21, 5, 26, 9),  "1", "wood_tiling_planks"),
        (L.SMITHY, (5, 22, 10, 26), "1", "tiling_stone_01a"),
        (L.TEMPLE, (21, 22, 26, 26), "2", "stone_ground_moss_aitw_mossy_stone"),
    ]
    for c, (hx0, hy0, hx1, hy1), rd, roof_tex in houses:
        g.rect(hx0, hy0, hx1, hy1, rd, "0")         # house walls, raised storeys
        wall_top = 20 * (int(rd) + 1)               # '1'=2 storeys, '2'=3 storeys
        crest = wall_top + 10                       # plateau: +0.5 storey
        # interior corner region — the wall cells' OUTER corners stay at yard
        # level, so the 0 -> wall-top slope runs UNDER the wall meshes and the
        # roof emerges exactly at the wall top (no grass skirt outside).
        ix0, ix1 = 2 * (hx0 + 1), 2 * hx1
        iy0, iy1 = 2 * (hy0 + 1), 2 * hy1
        cxm, cym = (ix0 + ix1) // 2, (iy0 + iy1) // 2
        half_w, half_d = (ix1 - ix0) // 2, (iy1 - iy0) // 2
        for cy in range(iy0, iy1 + 1):
            for cx in range(ix0, ix1 + 1):
                d = max(abs(cx - cxm) / half_w, abs(cy - cym) / half_d)
                v = crest if d <= 0.3 else wall_top + round((crest - wall_top) * (1 - d))
                put_height(cx, cy, v)
                paint[cy][cx] = "z"                 # roof surface, texture below

    # ---- storefront bays: cut each compound's 2-wide facade mouth and the
    # matching 2-wide door in the house wall behind it — physical entrances
    # (same class as the gate mouths); shop entry stays marker-carried.
    for c, (hx0, hy0, hx1, hy1), _rd, _tex in houses:
        facade = c["y1"] if c["y1"] < L.G // 2 else c["y0"]  # facade faces the street
        door_row = hy1 if hy1 < L.G // 2 else hy0            # house wall at the bay
        for x in (c["marker"][0], c["marker"][0] + 1):
            g.clear(x, facade)
            floors[facade][x] = "."
            g.clear(x, door_row)
            floors[door_row][x] = "."

    # ---- storefront doors: the LIVE doorway piece harvested from the editor's
    # own save (Ythryn Door1U 01 — kind: door, spawn: door, piece: Door1U,
    # cells ['wdw']; the corpus name Dungeon Doorway2U 01 is loader-dead).
    # One placement per mouth cell, FILE placement frame (the corpus samples
    # put door holes on open cells in file coordinates, never flipped).
    # Placements carry no id (L55: optional); the prefab id is fixed so
    # regenerations are byte-stable.
    door_prefab_id = "1d00r51u01y00e00000000000000a001"
    prefabs = [{"id": door_prefab_id, "name": "Ythryn Door1U 01", "kind": "door",
                "spawn": "door", "piece": "Door1U", "x": 0, "y": 0,
                "cells": ["wdw"]}]
    door_placements = []
    for c, (hx0, hy0, hx1, hy1), _rd, _tex in houses:
        facade = c["y1"] if c["y1"] < L.G // 2 else c["y0"]
        for x in (c["marker"][0], c["marker"][0] + 1):
            door_placements.append({"prefab": door_prefab_id,
                                    "x": x - 1, "y": facade, "level": 0,
                                    "turns": 0})   # d cell of 'wdw' lands on x

    # ---- plain walls stand 1 storey ('0') where no roof has claimed the cell
    for y in range(L.G):
        for x in range(L.G):
            if g.walls[y][x] == S[0] and floors[y][x] == ".":
                floors[y][x] = "0"
    w, k = g.dump()
    # roof paint: one groundLayers entry per house, z over its roof corners
    layers = []
    for c, (hx0, hy0, hx1, hy1), _rd, roof_tex in houses:
        rows = [["."] * nc for _ in range(nr)]
        for cy in range(2 * hy0, 2 * hy1 + 1):
            for cx in range(2 * hx0, 2 * hx1 + 1):
                rows[cy][cx] = "z"
        layers.append({"texture": roof_tex,
                       "rows": ["".join(r) for r in rows]})
    return (w, k, ["".join(r) for r in floors],
            ["".join(r) for r in terrain], layers, prefabs, door_placements)


def paint_ground(regions, texture):
    """Corner-grid groundLayers entry (x1-grammar): (2*G+1) rows of letters,
    '.' untouched, a..z = texture blend, z = full."""
    n = 2 * L.G + 1
    grid = [["."] * n for _ in range(n)]
    for (x0, y0, x1, y1) in regions:
        for cy in range(2 * y0, 2 * y1 + 2):
            for cx in range(2 * x0, 2 * x1 + 2):
                if 0 <= cx < n and 0 <= cy < n:
                    grid[cy][cx] = "z"
    return {"texture": texture, "rows": ["".join(r) for r in grid]}


def scene(name, size_x, size_y, walls, kits, floors=None, texture="grass_02b",
          prefabs=None, placements=None, terrain=None, ground_layers=None):
    d = {
        "version": 13, "name": name,
        "kits": ["PlebDungeon"],
        "ground": {"texture": texture},
        "sizeX": size_x, "sizeY": size_y,
        "floors": floors if floors is not None else ["." * size_x] * size_y,
        "walls": walls, "wallKits": kits,
    }
    if terrain is not None:
        d["terrain"] = terrain
    if ground_layers:
        d["groundLayers"] = ground_layers
    if prefabs:
        d["prefabs"] = prefabs
    if placements:
        d["placements"] = placements
    return d


def main():
    walls, kits, floors, terrain, layers, prefabs, placements = build_city()
    print(f"city wall cells: {sum(1 for r in walls for c in r if c != '.')}, "
          f"floored cells: {sum(1 for r in floors for c in r if c != '.')}")
    p = BOOK / "levels" / "GalathCrossing.lvl"
    # CRLF worktree contract (L40): the generator's yaml.dump writes LF; the
    # worktree artifact is CRLF (index stays LF via .gitattributes eol=crlf).
    # Ground back to grass (grass on hills/ground is correct — user verdict);
    # the roofs are terrain mounds painted per shop via groundLayers (PeakRoof
    # probe verdicts), each starting at its wall-top storey height.
    yaml.dump(scene("GalathCrossing", L.G, L.G, walls, kits, floors,
                    texture="grass_02b", terrain=terrain, ground_layers=layers,
                    prefabs=prefabs, placements=placements),
              open(p, "w", newline="\r\n"), sort_keys=False, width=1000)
    print(f"wrote {p}")


if __name__ == "__main__":
    main()
