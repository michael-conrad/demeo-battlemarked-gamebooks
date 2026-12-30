"""Galath city layout DEV-32 — single source of truth (32x32 dev board).

Mirror-symmetric design: anything at (x, y) is both-frame-safe iff its
2x2 footprint rows straddle the y=15/16 mirror seam or its columns/rows
stay on open ground in BOTH frames. Widths: street/avenue 2, lanes 2.
y rows top(north)→bottom(south) in file order; the game flips rows.
"""
G = 32

# ---- street bands (open ground)
MAIN_STREET_Y = (15, 16)       # full length
AVENUE_X = (15, 16)            # full length
WEST_LANE_X = (13, 14)
EAST_LANE_X = (17, 18)
NORTH_LANE_Y = (13, 14)
SOUTH_LANE_Y = (17, 18)
APPROACH_W_X = (1, 2)          # west approach street (ring col 0 → lane 13)
APPROACH_E_X = (29, 30)        # east approach street (to the east gate)

# ---- shop buildings (the storefronts themselves): wall rings raised to
# 2-3 storeys fronting the street, 2-wide mouths in the facade (physical
# mouths, same class as the gate mouths), the door marker standing just
# outside on the street band; the interaction carries shop entry. Each
# building carries a GABLED terrain roof — edge at the wall-top storey,
# ridge (+1.5 storeys) along the facade axis — painted its own corpus-live
# texture via groundLayers. The compound rings are gone: the buildings ARE
# the street-facing constructs, no hill-in-a-walled-yard.
BUILDINGS = [
    dict(name="apoth",  marker=(7, 15),  x0=4,  x1=11, y0=7,  y1=12,  storeys="1",
         roof="stone_ground_moss_aitw"),
    dict(name="scroll", marker=(23, 15), x0=20, x1=27, y0=7,  y1=12,  storeys="1",
         roof="wood_tiling_planks"),
    dict(name="smithy", marker=(7, 16),  x0=4,  x1=11, y0=19, y1=24,  storeys="1",
         roof="tiling_stone_01a"),
    dict(name="temple", marker=(23, 16), x0=20, x1=27, y0=19, y1=24,  storeys="2",
         roof="stone_ground_moss_aitw_mossy_stone"),
]
APOTH  = dict(name="apoth",  x0=3,  x1=12, y0=3,  y1=12,  marker=(7, 15))
SCROLL = dict(name="scroll", x0=19, x1=28, y0=3,  y1=12,  marker=(23, 15))
SMITHY = dict(name="smithy", x0=3,  x1=12, y0=19, y1=28,  marker=(7, 16))
TEMPLE = dict(name="temple", x0=19, x1=28, y0=19, y1=28,  marker=(23, 16))

# ---- map markers
BARROW = (17, 15)              # provisioner, plaza-east lane junction
NOBLE_GUARD = (14, 14)         # Corvin, gate watch (plaza-north)
REFERENCE_MARKERS = [("DefaultHealingFountain", (13, 15))]

ROGUES = [
    ("piece_13", (13, 22), 0), ("piece_13", (17, 22), 90),
    ("piece_13", (13, 9), 180),
    ("piece_14", (13, 24), 0),   # thug, west lane below the market
]

# ---- city gate exit markers (2x2Exit; ring cells force-blocked in both frames)
# north: layout (15,29) -> spawn (15,2);   south: layout (15,2) -> spawn (15,29)
# (the flip places each marker at the OPPOSITE frame's gate mouth; footprints
#  ride the avenue, open in both frames). east: (29,16) -> spawn (29,15).
GATES = {"east": ((29, 16), 270), "north": ((15, 29), 180), "south": ((15, 2), 0)}
GATE_COLS_ROWS = dict(east=[(G - 1, y) for y in (15, 16)],
                      north=[(x, 0) for x in AVENUE_X],
                      south=[(x, G - 1) for x in AVENUE_X])

# ---- shopfront merchants: (piece, anchor) layout-frame pairs on the street
# band, each flanking its shop's 2-wide door bay. Every anchor's 2x2 footprint
# [y..y+1]x[x..x+1] is wall-free, rim-free and piece-disjoint in BOTH placement
# frames (E13 discipline) — the band rows 15/16 self-mirror, so "in front of
# the shop" holds under either frame reading.
MERCHANTS = [
    ("piece_5", (5, 15)),    # Marla, Apothecary — west of the apoth door bay
    ("piece_11", (9, 16)),   # Brakka the Smith — east of the smithy door bay
    ("piece_6", (21, 15)),   # Vellum, Scrollwright — west of the scroll bay
    ("piece_8", (21, 16)),   # Custodian Yara — west of the temple door bay
]

# party spawns
PLAZA_SPAWN = [[14, 14], [17, 14], [14, 17], [17, 17]]   # mirror-safe corners
SHOP_PORCH_SPAWNS = {   # party drop when leaving each shop (layout coords)
    "piece_1": [[6, 13], [9, 13], [6, 14], [9, 14]],
    "piece_2": [[22, 13], [25, 13], [22, 14], [25, 14]],
    "piece_3": [[6, 18], [9, 18], [6, 17], [9, 17]],
    "piece_4": [[22, 18], [25, 18], [22, 17], [25, 17]],
}
