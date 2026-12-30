#!/usr/bin/env python3
"""Generate Galath's Crossing (dev-32) — compact mirror-symmetric town.

Board 32x32 (layout galath_layout L): ring wall with three 2-wide gate gaps;
four shop BUILDINGS fronting the street (the storefronts themselves — no
compound rings), each with a 2-wide facade mouth aligned to its door marker,
walls raised to 2 storeys ('1' floors digit on wall cells; temple '2'), and a
FLAT PLATE ROOF: floors digit on the interior cells hangs plates at the
wall-top storey (Terrain Probe verdict — plates hover at storey height, never
from the ground). Paint A/B: apoth + smithy roofs painted via groundLayers
(does the paint reach storey plates? one boot answers). Ground: grass (grass
on hills/ground is correct). Storefront doors are parked pending a LIVE
doorway piece name (Dungeon Doorway2U 01 + Ythryn Door1U 01 both loader-dead).
Also regenerates the three generated interiors (Apothocary is user-authored
and left untouched). Prop dressing is parked behind ENABLE_PROPS.
"""
from pathlib import Path
import sys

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

    # ring wall with 2-wide gate gaps (avenue mouths + east street mouth);
    # gaps = (x, y) cell pairs from the layout contract's GATE_COLS_ROWS
    g.hline(0, L.G - 1, 0, *S, gaps=L.GATE_COLS_ROWS["north"])
    g.hline(0, L.G - 1, L.G - 1, *S, gaps=L.GATE_COLS_ROWS["south"])
    g.vline(0, 1, L.G - 2, *S)
    g.vline(L.G - 1, 1, L.G - 2, *S, gaps=L.GATE_COLS_ROWS["east"])

    # ---- shop buildings: wall rings FRONTING the street with SLOPED PLATE
    # ROOFS. Plates hover at storey height (Terrain Probe verdict), so giving
    # the eaves rows the wall-top digit and stepping the middle band one
    # storey higher makes a stepped slope rising away from each eave — a
    # gable read as discrete slabs. The slope has WALLS UNDER IT: inner side
    # walls (1 cell in from the perimeter, storeys = wall-top) rise along the
    # flanks and carry the mid-band plates visually, like a gable's raised
    # side walls. Facade mouths aligned to the door markers, still cut
    # through the whole roof band so the mouth is visible from the street.
    layers = []
    for b in L.BUILDINGS:
        x0, x1, y0, y1 = b["x0"], b["x1"], b["y0"], b["y1"]
        rd = b["storeys"]                       # wall-top storeys (also eaves plate)
        ridge = chr(ord(rd) + 1)                # mid-band plate, one storey up
        g.rect(x0, y0, x1, y1, "0", "0")        # perimeter walls (kit stone)
        for yy in range(y0, y1 + 1):            # eaves rows rd, middle ridge
            for xx in range(x0, x1 + 1):
                floors[yy][xx] = rd if yy in (y0, y1) else ridge
        for xx in range(x0 + 1, x1):            # inner side walls under the slope
            for yy in (y0 + 1, y1 - 1):
                g.put(xx, yy, "0", "0")
                floors[yy][xx] = rd
        front = y1 if y1 < L.G // 2 else y0     # facade faces the street
        for x in (b["marker"][0], b["marker"][0] + 1):
            g.clear(x, front)                   # 2-wide storefront mouth
            floors[front][x] = "."
        tex = {"apoth": "stone_ground_moss_aitw",
               "scroll": "wood_tiling_planks",
               "smithy": "tiling_stone_01a",
               "temple": "stone_ground_moss_aitw_mossy_stone"}.get(b["name"])
        if tex:                                     # paint-reach A/B
            rows = [["."] * nc for _ in range(nr)]
            for cy in range(2 * y0, 2 * y1 + 1):
                for cx in range(2 * x0, 2 * x1 + 1):
                    rows[cy][cx] = "z"
            layers.append({"texture": tex, "rows": ["".join(r) for r in rows]})

    # ---- plain walls stand 1 storey ('0') where no roof has claimed the cell
    for y in range(L.G):
        for x in range(L.G):
            if g.walls[y][x] == S[0] and floors[y][x] == ".":
                floors[y][x] = "0"
    w, k = g.dump()
    return w, k, ["".join(r) for r in floors], layers


def scene(name, size_x, size_y, walls, kits, floors=None, texture="grass_02b",
          prefabs=None, placements=None, ground_layers=None):
    d = {
        "version": 13, "name": name,
        "kits": ["PlebDungeon"],
        "ground": {"texture": texture},
        "sizeX": size_x, "sizeY": size_y,
        "floors": floors if floors is not None else ["." * size_x] * size_y,
        "walls": walls, "wallKits": kits,
    }
    if ground_layers:
        d["groundLayers"] = ground_layers
    if prefabs:
        d["prefabs"] = prefabs
    if placements:
        d["placements"] = placements
    return d


def main():
    walls, kits, floors, layers = build_city()
    print(f"city wall cells: {sum(1 for r in walls for c in r if c != '.')}, "
          f"floored cells: {sum(1 for r in floors for c in r if c != '.')}")
    p = BOOK / "levels" / "GalathCrossing.lvl"
    # CRLF worktree contract (L40): the generator's yaml.dump writes LF; the
    # worktree artifact is CRLF (index stays LF via .gitattributes eol=crlf).
    yaml.dump(scene("GalathCrossing", L.G, L.G, walls, kits, floors,
                    texture="grass_02b", ground_layers=layers),
              open(p, "w", newline="\r\n"), sort_keys=False, width=1000)
    print(f"wrote {p}")


if __name__ == "__main__":
    main()
