#!/usr/bin/env python3
"""Build campaign.yaml + every scenario encounter file for Galath — circuit v6.

Structure: one 128x128 street map; each shop door is an interactable marker
piece (piece_1..4 with interactionFile) whose canonical popup advances to that
shop's dedicated interior level; every interior exit hands the party back to
the street (goToNextStep → the next city step); gate markers (2x2Exit)
hand out to the overview map (goToWorldMap). No shop-to-shop chaining.

Encounter-id discipline: the editor ships duplicate ids across steps in its own
sample campaign, but the Problems panel flags avoidable noise — so every step
level file uses step-unique ids (LeaveCity_N / SlumGateWarning_N / BackFromX)
and its spawn entries bind the matching interaction name. Interactions must
only exist in the step file the spawned piece appears in (no dead leftovers).
"""
from pathlib import Path
import sys
import yaml
sys.path.insert(0, str(Path(__file__).resolve().parent))
import galath_layout as L

BOOK = Path(__file__).resolve().parent.parent / "books" / "Galath_Gallahads_Adventures"
ENC = BOOK / "encounters"
PIECE_ENC = ENC / "pieces"

# Each store = a UNIQUE shipped scene (engine-authored interior: roofs,
# furniture, torchlight). Hero drops + 2x2Exit return markers reuse the
# community campaigns' proven on-scene coordinates (Fort_Bab_1 / Greek).
SHOPS = [
    # marker(lane), flag, display, flavor, step id,
    # (scene, scene heroes, scene exit), note, exit text
    ((7, 15), "PotionsVisited", "The Apothecary",
     "The Apothecary's green door. The scent of dried herbs and vinegar drifts from within.",
     "ApothFloor",
     ("LevelDefinition_C01_08_EmeraldTavern_Night",
      [[15, 30], [14, 30], [15, 29], [14, 29]], ([12, 29], 180)), "piece_1",
     "Inside the Apothecary — the dim night parlour", "BackFromApoth"),
    ((23, 15), "ScrollsVisited", "The Scroll Emporium",
     "The Scroll Emporium's tall door, warded glyphs faintly glowing on its frame.",
     "ScrollFloor",
     ("LevelDefinition_C01_02_EmeraldTavern",
      [[16, 30], [17, 29], [18, 30], [16, 28]], ([13, 29], 225)), "piece_2",
     "Inside the Scroll Emporium — the warm great hall", "BackFromScroll"),
    ((7, 16), "SuppliesVisited", "The Smithy",
     "The Smithy's iron-banded door. Heat rolls out from the cracks.",
     "SmithyFloor",
     ("LevelDefinition_C99_01_BasicTutorial",
      [[29, 8], [30, 9], [31, 8], [30, 7]], ([29, 7], 270)), "piece_3",
     "Inside the Smithy — the keep's forge halls", "BackFromSmithy"),
    ((23, 16), "TempleVisited", "The Temple of the Gods",
     "The Temple of the Gods' broad doors, worn smooth by pilgrims' hands.",
     "TempleFloor",
     ("LevelDefinition_C01_09_Hotenow_10",
      [[31, 29], [33, 29], [32, 28], [32, 30]], ([7, 7], 180)), "piece_4",
     "The temple nave: the stone undercroft", "BackFromTemple"),
]

PRIO = {  # the door opens only after the prior shop is visited
    "ScrollFloor": "PotionsVisited",
    "SmithyFloor": "ScrollsVisited",
    "TempleFloor": "SuppliesVisited",
}

CITY_INTRO = '''encounter CityIntro "First steps in Galath" on startRound(round: 1) {  // @0,0

    if flags(flags: [GalathTownVisited]) goto end;           // @120,20
    flags(set: [GalathTownVisited]);                         // @120,60
    popup {                                                  // @120,100
        page(text: "GALATH'S CROSSING (dev board). One avenue runs north to south, one street east to west; the Apothecary, Scroll Emporium, Smithy and Temple hold four walled courtyards around the plaza — each door opens its own store interior. The ring wall is broken by the north, south and east gates.");  // @140,140
    }
    end;                                                     // @120,240
}'''

LEAVE_CITY = '''encounter LeaveCity_%d "Gate to the world" on interact() {

    popup(vote: party) {                                     // @120,40
        page(text: "Pass through the gate and out of Galath's Crossing, into the wide world.");  // @140,80
        option(text: "Onward.") {
            goToWorldMap();                                  // @200,140
            end;                                             // @200,180
        }
        option(text: "Not yet.") {
            end;                                             // @200,300
        }
    }
}'''


def back_from(step_id, exit_text):
    name = dict((s[4], s[8]) for s in SHOPS)[step_id]
    disp = dict((s[4], s[2]) for s in SHOPS)[step_id]
    return (f'encounter {name} "Back to the streets" on interact() {{            // @0,0\n'
            '\n'
            '    popup(vote: party) {                                     // @120,40\n'
            f'        page(text: "{exit_text}");  // @140,80\n'
            '        option(text: "Yes.") {\n'
            '            goToNextStep();                                  // @180,140\n'
            '            end;                                             // @180,180\n'
            '        }\n'
            '        option(text: "Stay a while longer.") {\n'
            '            end;                                             // @180,300\n'
            '        }\n'
            '    }\n'
            '}')


def scenes_list(old):
    base = [("levels/GalathCrossing.lvl", L.G, L.G),
            ("levels/Apothocary.lvl", 40, 40),
            ("levels/ScrollEmporium.lvl", 24, 18),
            ("levels/Smithy.lvl", 20, 14),
            ("levels/TempleOfTheGods.lvl", 30, 22)]
    out = [{"version": 13, "file": f, "sizeX": x, "sizeY": y} for f, x, y in base]
    have = {e["file"] for e in out}
    for e in old.get("scenes") or []:        # preserve editor-added scenes (x1)
        if e.get("file") not in have:
            out.append({"version": 13, "file": e["file"],
                        "sizeX": e.get("sizeX"), "sizeY": e.get("sizeY")})
    return out


def campaign():
    old = yaml.safe_load(open(BOOK / "campaign.yaml"))
    old_pieces = {p["id"]: p for p in old["pieces"]}

    marker_names = ["The Apothecary door", "The Scroll Emporium door",
                    "The Smithy door", "The Temple door"]

    def marker(pid, display):
        return {"id": pid, "displayName": display, "nameNumber": 1,
                "kind": "interactable", "preset": "object",
                "overrideStats": False, "overrideCards": False,
                "view": "BoulderBarricad", "size": "Medium",
                "showBaseplate": True, "visualScale": 0.5,
                "hp": 1, "attack": 0, "movementRange": 0,
                "interactionFile": f"encounters/pieces/{pid}.enc"}

    pieces = [marker(f"piece_{i+1}", marker_names[i]) for i in range(4)]
    for pid in ["piece_5", "piece_6", "piece_7", "piece_8", "piece_9", "piece_10"]:
        pieces.append(old_pieces[pid])   # counters, shrines, custodian, wagon
    pieces.append(old_pieces["piece_11"])   # Brakka
    pieces.append(old_pieces["piece_12"])   # Corvin, Gate Watch
    pieces.append(old_pieces["piece_13"])   # Cutpurse
    old_pieces["piece_13"]["aiBehaviour"] = "SkittishScrapper"  # attack-or-flee
    pieces.append(old_pieces["piece_14"])   # Alley Thug (stays and brawls)
    L33 = ("[probe-grade city-life creatures: Skittish is unproven-in-corpus "
           "(class SkittishAIBehaviour exists); one instance each — editor "
           "badge/load tells, revert to SkittishScrapper if flagged]")
    pieces.append({
            "id": "piece_15", "displayName": "Market Loafer", "nameNumber": 1,
            "kind": "creature", "overrideStats": False, "overrideCards": False,
            "view": "Ailin", "size": "Medium", "showBaseplate": True,
            "visualScale": 1, "hp": 10, "attack": 0, "movementRange": 4,
            "aiBehaviour": "FollowPlayer", "barkGroup": "HumanFemale",
            "meleeAttack": "MeleeAttack", "cards": []})
    pieces.append({
            "id": "piece_16", "displayName": "Shy Vendor", "nameNumber": 1,
            "kind": "creature", "overrideStats": False, "overrideCards": False,
            "view": "Zedokar", "size": "Medium", "showBaseplate": True,
            "visualScale": 1, "hp": 6, "attack": 0, "movementRange": 4,
            "aiBehaviour": "Skittish", "barkGroup": "HumanFemale",
            "meleeAttack": "MeleeAttack", "cards": []})
    pieces.append({
        "id": "piece_17", "displayName": "Temple Spirit", "nameNumber": 1,
        "kind": "creature", "overrideStats": False, "overrideCards": False,
        "view": "HealingSpirit", "size": "Medium", "showBaseplate": True,
        "visualScale": 1, "hp": 12, "attack": 0, "movementRange": 3,
        "aiBehaviour": "Skittish", "meleeAttack": "MeleeAttack", "cards": []})
    pieces.append({
        "id": "piece_18", "displayName": "Alley Rat", "nameNumber": 1,
        "kind": "creature", "overrideStats": False, "overrideCards": False,
        "view": "Rat", "size": "Medium", "showBaseplate": True,
        "visualScale": 1, "hp": 3, "attack": 0, "movementRange": 6,
        "aiBehaviour": "Skittish", "meleeAttack": "MeleeAttack", "cards": []})
    pieces.append({
        "id": "piece_19", "displayName": "Temple Warden", "nameNumber": 1,
        "kind": "interactable", "preset": "character",
        "overrideStats": False, "overrideCards": False,
        "view": "AravilarDurothil", "size": "Medium",
        "showBaseplate": True, "visualScale": 1,
        "hp": 1, "attack": 0, "movementRange": 0,
        "interactionFile": "encounters/pieces/piece_19.enc"})

    def sp(piece, at, rot=0, interaction=None):
        e = {"at": list(at), "piece": piece, "rotation": rot}
        if interaction:
            e["interaction"] = interaction
        return e

    def flipCity(y):
        return (L.G - 1) - y

    def city_step(step_id, heroes):
        n = int(step_id.split("_")[-1])
        enemies = [sp("2x2Exit", at, rot, f"LeaveCity_{n}")
                   for at, rot in L.GATES.values()]
        for i, (mk, _flag, _d, _f, _sid, _scene, _key, _note, _tx) in enumerate(SHOPS):
            # door marker stands on the lane just outside the sealed wall
            enemies.append(sp(["piece_1", "piece_2", "piece_3", "piece_4"][i],
                              mk, 0))
        for pid, at in L.MERCHANTS:           # shopfront merchants, every step
            enemies.append(sp(pid, at, 0))
        enemies.append(sp("piece_12", L.NOBLE_GUARD))
        if n in (1, 3, 4, 5):                 # city life by district
            if n in (1, 5):                   # market-adjacent strays
                enemies.append(sp("piece_15", (17, 14)))
            if n == 1:                        # shy vendor, plaza-south
                enemies.append(sp("piece_16", (14, 17)))
            if n == 3:                        # lane vermin
                enemies.append(sp("piece_18", (13, 18)))
            if n == 4:                        # temple precinct
                enemies.append(sp("piece_17", (26, 15)))
                enemies.append(sp("piece_19", (25, 14)))
        enemies.append(sp("piece_7", L.BARROW))
        enemies.extend(sp(pid, at, rot) for pid, at, rot in L.ROGUES)
        enemies.extend(sp(pid, at) for pid, at in L.REFERENCE_MARKERS
                       if pid == "DefaultHealingFountain")
        for e in enemies:
            e["at"] = [e["at"][0], flipCity(e["at"][1])]
        heroes = [[hx, flipCity(hy)] for hx, hy in heroes]
        # editor rule: step displayNames must be unique within a scenario
        return {"id": step_id, "type": "level", "displayName": f"The Streets ({n}/5)",
                "level": "custom/GalathCrossing", "enableAiDirector": False,
                "friendlyArea": False,
                "spawn": {"static": {"heroSpawns": heroes, "enemies": enemies}},
                "encountersFile": f"encounters/scenario_1.{step_id}.enc"}

    def shop_step(sid, disp, scene, heroes, enemies):
        return {"id": sid, "type": "level", "displayName": disp, "level": scene,
                "enableAiDirector": False, "friendlyArea": False,
                "spawn": {"static": {"heroSpawns": heroes, "enemies": enemies}},
                "encountersFile": f"encounters/scenario_1.{sid}.enc"}

    steps = [city_step("CityStreets_1", L.PLAZA_SPAWN)]
    for (_mk, flag, disp, flavor, sid, scene, _pkey, disp_note, exit_text) in SHOPS:
        scene_name, scene_heroes, (ex_at, ex_rot) = scene
        ienemies = [{"at": list(ex_at), "piece": "2x2Exit",
                     "interaction": exit_text, "rotation": ex_rot}]
        steps.append(shop_step(sid, disp_note, scene_name, scene_heroes, ienemies))
        steps.append(city_step(
            f"CityStreets_{len([s for s in steps if s['id'].startswith('CityStreets')]) + 1}",
            L.SHOP_PORCH_SPAWNS[_pkey]))

    flags = list(old["flags"])
    have = {f["id"] for f in flags}
    for fid, desc in [("PotionsVisited", "Set when the party enters the Apothecary."),
                      ("ScrollsVisited", "Set when the party enters the Scroll Emporium."),
                      ("SuppliesVisited", "Set when the party enters the Smithy."),
                      ("TempleVisited", "Set when the party enters the Temple."),
                      ("GalathTownVisited", "Intro gate."),
                      ("BlessingOfSelune", "Moon Shrine one-time prayer."),
                      ("BlessingOfTymora", "Coin Shrine one-time coin.")]:
        if fid not in have:
            flags.append({"id": fid, "displayName": fid, "scope": "Campaign",
                          "description": desc})

    return {
        "schemaVersion": 24,
        "guid": old["guid"],
        "revision": 7,
        "lastEditedBy": old.get("lastEditedBy", ""),
        "lastEditedBySignature": old.get("lastEditedBySignature", ""),
        "displayName": "Galath Gallahad's Adventures",
        "description": "Galath's Crossing dev board: one 32x32 street map; interactive door markers lead into each shop's courtyard, every exit returns to the street, gates to the overview map.",
        "language": "en",
        "loadingScreen": old["loadingScreen"],
        "mapScene": old["mapScene"],
        "launchSettings": old["launchSettings"],
        "flags": flags,
        "pieces": list({pc["id"]: pc for pc in reversed(pieces)}.values())[::-1],
        "scenes": scenes_list(old),
        "scenarios": [{
            "id": "scenario_1",
            "displayName": "Galath's Crossing",
            "description": "The dev town: plaza market, four shop courtyards, gates to the overview map.",
            "mapPos": {"x": 0.5, "y": 0.5},
            "markerKind": "mainQuest", "markerIcon": "MapMarkersIcon_Tavern",
            "steps": steps,
        }],
    }


def write_step_encounters():
    # city steps: intro (first only) + per-step gate flow (dev town: no slums)
    (ENC / "scenario_1.CityStreets_1.enc").write_text(
        "\n\n".join([CITY_INTRO, LEAVE_CITY % 1]) + "\n")
    for n in range(2, 6):
        (ENC / f"scenario_1.CityStreets_{n}.enc").write_text(
            LEAVE_CITY % n + "\n")
    # interior steps: unique back-to-street interactions
    for sid in ("ApothFloor", "ScrollFloor", "SmithyFloor", "TempleFloor"):
        exit_text = ("Step back out into the street of Galath's Crossing?"
                     if sid == "TempleFloor"
                     else "Step back out onto the street of Galath's Crossing?")
        (ENC / f"scenario_1.{sid}.enc").write_text(back_from(sid, exit_text) + "\n")
    print("step encounters written (unique ids per step)")


def write_marker_encounters():
    """pieces/piece_1..4.enc — canonical gated door popups, advance a step."""
    prior = {  # step-level prior flag per marker
        "piece_1": None,
        "piece_2": "PotionsVisited",
        "piece_3": "ScrollsVisited",
        "piece_4": "SuppliesVisited",
    }
    for j, (_bay, flag, disp, flavor, _sid, _lvl, _pkey, _note, _tx) in enumerate(SHOPS):
        pid = f"piece_{j+1}"
        browsed = (f"A clerk waves you along — you've already browsed {disp} "
                   "this visit through town.")
        not_yet = f"{disp} will open to you presently — run your errands in town first."
        lines = [f'encounter {pid} "{disp}" on interact() {{            // @0,0', '',
                 f'    if flags(flags: [{flag}]) goto _browsed;          // @120,20']
        if prior[pid]:
            lines += [f'    if flags(flags: [{prior[pid]}]) goto _live;    // @120,60',
                      '    popup {                                          // @120,100',
                      f'        page(text: "{not_yet}");                      // @140,140',
                      '    }',
                      '    end;                                             // @120,220',
                      '',
                      '    _live: {                                         // @120,260',
                      '        popup {                                      // @140,280',
                      f'            page(text: "{flavor}", speaker: InteractedPiece);  // @160,320',
                      '            option(text: "Step inside.") {',
                      f'                flags(set: [{flag}]);                // @200,380',
                      '                goToNextStep();                      // @200,420',
                      '                end;                                 // @200,460',
                      '            }',
                      '            option(text: "Not yet.") {',
                      '                end;                                 // @200,560',
                      '            }',
                      '        }',
                      '        end;                                         // @140,620',
                      '    }']
        else:
            lines += ['    popup {                                          // @120,260',
                      f'        page(text: "{flavor}", speaker: InteractedPiece);  // @140,300',
                      '        option(text: "Step inside.") {',
                      f'            flags(set: [{flag}]);                    // @180,360',
                      '            goToNextStep();                          // @180,400',
                      '            end;                                     // @180,440',
                      '        }',
                      '        option(text: "Not yet.") {',
                      '            end;                                     // @180,540',
                      '        }',
                      '    }']
        lines += ['',
                  '    _browsed: {                                      // @120,700',
                  '        popup {                                      // @140,720',
                  f'            page(text: "{browsed}");                  // @160,760',
                  '        }',
                  '        end;                                         // @140,820',
                  '    }',
                  '}']
        (PIECE_ENC / f"{pid}.enc").write_text("\n".join(lines) + "\n")
    print("marker encounters written")


def main():
    data = campaign()
    with open(BOOK / "campaign.yaml", "w") as f:
        yaml.dump(data, f, sort_keys=False, width=400, allow_unicode=True)
    print("campaign.yaml written")
    write_step_encounters()
    write_marker_encounters()


if __name__ == "__main__":
    main()
