#!/usr/bin/env python3
"""KitProbe_1 — disposable visual probe: kit swatches + storey tests.

One 40x40 board, three rows of small rooms:
  top row    : 7 kit families, one room each, 1 storey, each with a door gap
  middle row : same kit (TowerOfTwilight) at storeys 2/3/4 (floors digits 1/2/3)
  bottom row : wallKitsAbove tests (upper storey as full roof vs wall-ring only)
Verdict expected in one boot: which kit reads as a 'house', do storey digits
raise walls, and does wallKitsAbove render roofs.
"""
import os
import uuid

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "books", "KitProbe_1")

SIZE = 40
KITS = ["PlebTowerOfTwilight", "PlebDungeon", "PlebDungeonMossy",
        "PlebDungeonOfDeath", "PlebHotenow", "PlebFrostkeep", "PlebYthryn"]


def blank():
    return [["." for _ in range(SIZE)] for _ in range(SIZE)]


def room(grid, kgrid, fgrid, x, y0, w, kit_idx, storey_digit):
    """Draw an open-top room: wall ring, south door gap, kit + storey marks."""
    south = y0 + 3
    for y in range(y0, y0 + 4):
        for x2 in range(x, x + w):
            edge = y in (y0, south) or x2 in (x, x + w - 1)
            if edge and not (y == south and x2 == x + 1):   # door gap
                grid[y][x2] = "0"
                kgrid[y][x2] = str(kit_idx)
                fgrid[y][x2] = storey_digit


def dump(grid):
    return ["".join(row) for row in grid]


def main():
    walls, kits_g, floors = blank(), blank(), blank()

    # top row: 7 kit swatches, 1 storey ('0'), spaced 5 apart
    for k, x in enumerate((4, 9, 14, 19, 24, 29, 34)):
        room(walls, kits_g, floors, x, 5, 4, k, "0")

    # middle row: TowerOfTwilight at 2/3/4 storeys (floors digits 1/2/3)
    for x, sd in zip((8, 15, 22), "123"):
        room(walls, kits_g, floors, x, 14, 4, 0, sd)
    # fix their kit marks to TowerOfTwilight (room() wrote '0' already; explicit)

    # bottom row: wallKitsAbove tests at y 24..28
    # C1 (x=8):  storey 2 ('1'-> two storeys), no above-layer
    # C2 (x=16): storey 2, above storey 1 = FULL plate (roof test)
    # C3 (x=24): storey 4 ('3'), above storey 2 = wall ring only (facade test)
    room(walls, kits_g, floors, 8, 24, 4, 0, "1")
    room(walls, kits_g, floors, 16, 24, 4, 0, "1")
    room(walls, kits_g, floors, 24, 24, 4, 0, "3")

    above1 = blank()
    above2 = blank()
    for y in range(24, 28):
        for x in range(16, 20):
            above1[y][x] = "0"          # full plate including interior
        for x in range(24, 28):
            edge = y in (24, 27) or x in (24, 27)
            if edge:
                above2[y][x] = "0"      # ring only, open interior

    lvl = {
        "version": 13,
        "name": "KitBoard",
        "kits": KITS,
        "ground": {"texture": "grass_02b"},
        "sizeX": SIZE,
        "sizeY": SIZE,
        "floors": dump(floors),
        "walls": dump(walls),
        "wallKits": dump(kits_g),
        "wallKitsAbove": [
            {"storey": 1, "rows": dump(above1)},
            {"storey": 2, "rows": dump(above2)},
        ],
    }
    os.makedirs(os.path.join(BOOK, "levels"), exist_ok=True)
    os.makedirs(os.path.join(BOOK, "encounters"), exist_ok=True)
    with open(os.path.join(BOOK, "levels", "KitBoard.lvl"), "w") as f:
        yaml.safe_dump(lvl, f, sort_keys=False, default_flow_style=False)

    campaign = {
        "schemaVersion": 24,
        "guid": uuid.uuid4().hex,
        "revision": 0,
        "displayName": "Kit Probe (disposable)",
        "description": "Which kit family reads as a building; how storeys and wallKitsAbove render.",
        "language": "en",
        "loadingScreen": "Campaign_1_Embers_Of_Chaos_0",
        "mapScene": "Assets/RG/Scenes/C01_Scenes/CampaignScenes/C01_AGreenPeace_MapScene.unity",
        "launchSettings": [{"displayName": "Kit Probe", "sortOrder": 0}],
        "flags": [],
        "pieces": [],
        "scenes": [{"version": 13, "file": "levels/KitBoard.lvl",
                    "sizeX": SIZE, "sizeY": SIZE}],
        "scenarios": [{
            "id": "scenario_1",
            "displayName": "Kit Probe",
            "description": "Kit swatches and storey tests.",
            "mapPos": {"x": 0.92, "y": 0.86},
            "markerKind": "mainQuest",
            "markerIcon": "MapMarkersIcon_Tavern",
            "steps": [{
                "id": "KitBoard",
                "type": "level",
                "displayName": "The Kit Board",
                "level": "custom/KitBoard",
                "encountersFile": "encounters/scenario_1.KitBoard.enc",
                "enableAiDirector": False,
                "friendlyArea": False,
                "spawn": {"static": {
                    "heroSpawns": [[26, 19], [27, 19], [26, 20], [27, 20]],
                    "enemies": [{"at": [36, 19], "piece": "2x2Exit",
                                 "rotation": 0, "interaction": "LeaveKitBoard"}],
                }},
            }],
        }],
    }
    with open(os.path.join(BOOK, "campaign.yaml"), "w") as f:
        yaml.safe_dump(campaign, f, sort_keys=False)

    enc = (
        'encounter KPIntro "Kit Probe" on startRound(round: 1) {   // @0,0\n'
        "\n"
        '    popup { page(text: "Top row L-R: TowerOfTwilight, Dungeon, '
        'DungeonMossy, DungeonOfDeath, Hotenow, Frostkeep, Ythryn - 1-storey '
        'rooms w/ doors. Mid row: 2/3/4-storey TowerOfTwilight. Bottom: '
        'wallKitsAbove tests (full plate vs wall ring). Which kits read as '
        'houses? Do storeys render taller?"); }\n'
        "    end;\n"
        "}\n"
        "\n"
        'encounter LeaveKitBoard "Leave the kit probe" on interact() {\n'
        "\n"
        '    popup(vote: party) { page(text: "Leave the kit probe?"); '
        'option(text: "Onward.") { goToWorldMap(); end; } '
        'option(text: "Not yet.") { end; } }\n'
        "}"
    )
    with open(os.path.join(BOOK, "encounters", "scenario_1.KitBoard.enc"), "w") as f:
        f.write(enc)
    print("KitProbe_1 written")


if __name__ == "__main__":
    main()
