"""Typed model of campaign.yaml (schemaVersion 24) — manifest, pieces, scenarios, steps.

Evidence policy: every field type below was observed in corpus (sample campaigns,
this repo's books) or in loader error text [log]. Fields NOT observed stay Optional
and are tolerated with warnings — the schema may grow with editor versions.
Parsing is structural + referential; the game is the final arbiter, this model is
the authoring-side guardrail.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import engine_vocab as V

HEX32 = re.compile(r"[0-9a-f]{32}")
PIECE_ID = re.compile(r"(?:piece|custom_\w+)_?\w*$")


@dataclass
class Problem:
    """One validation finding; the message mirrors the loader's own phrasing when it can."""
    level: str          # "error" | "warn" | "note"
    path: str           # "campaign.yaml: [scenario_1 › TownshipSquare_1 (level)] …"
    message: str

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


class _Problems:
    def __init__(self) -> None:
        self.items: list[Problem] = []

    def error(self, path: str, message: str) -> None:
        self.items.append(Problem("error", path, message))

    def warn(self, path: str, message: str) -> None:
        self.items.append(Problem("warn", path, message))

    def note(self, path: str, message: str) -> None:
        self.items.append(Problem("note", path, message))

    @property
    def errors(self) -> list[Problem]:
        return [p for p in self.items if p.level == "error"]

    @property
    def warns(self) -> list[Problem]:
        return [p for p in self.items if p.level == "warn"]

    @property
    def notes(self) -> list[Problem]:
        return [p for p in self.items if p.level == "note"]


def _need_str(d: dict, key: str, path: str, probs: _Problems, required: bool = True) -> str | None:
    v = d.get(key)
    if required and v is None:
        probs.error(path, f"{key} is required")
        return None
    if v is not None and not isinstance(v, str):
        probs.error(path, f"{key} must be a string, got {type(v).__name__}")
        return None
    return v


def _need_num(d: dict, key: str, path: str, probs: _Problems, required: bool = True) -> float | None:
    v = d.get(key)
    if required and v is None:
        probs.error(path, f"{key} is required")
        return None
    if v is not None and not isinstance(v, (int, float)) or isinstance(v, bool):
        probs.error(path, f"{key} must be a number")
        return None
    return v


def _need_bool(d: dict, key: str, path: str, probs: _Problems, required: bool = True) -> bool | None:
    v = d.get(key)
    if required and v is None:
        probs.error(path, f"{key} is required")
        return None
    if v is not None and not isinstance(v, bool):
        probs.error(path, f"{key} must be a bool")
        return None
    return v


def _need_list(d: dict, key: str, path: str, probs: _Problems, required: bool = True) -> list | None:
    v = d.get(key)
    if required and v is None:
        probs.error(path, f"{key} is required")
        return None
    if v is not None and not isinstance(v, list):
        probs.error(path, f"{key} must be a list")
        return None
    return v


# --------------------------------------------------------------------- manifest


@dataclass
class LaunchSetting:
    displayName: str
    sortOrder: int


@dataclass
class FlagDef:
    id: str
    displayName: str
    scope: str              # "Campaign" | "ScenarioStep" [corpus]
    description: str


@dataclass
class SceneEntry:
    version: int
    file: str               # "levels/<Name>.lvl" [corpus]
    sizeX: int
    sizeY: int
    scene_name: str = ""    # resolved from the .lvl's name field during cross-check


@dataclass
class DamageModifier:
    type: str               # DamageType registry name [metadata]
    multiplier: float


@dataclass
class Piece:
    id: str
    displayName: str
    kind: str               # "interactable" | "creature" [corpus]
    preset: str | None      # "character" | "object" [corpus]
    view: str
    size: str | None        # "Medium" | "Large"
    showBaseplate: bool
    visualScale: float
    hp: int | None          # creatures/interactables both carry hp in corpus
    attack: int | None
    movementRange: int | None
    interactionFile: str | None = None          # interactables
    cards: list[str] = field(default_factory=list)         # creatures
    meleeAttack: str | None = None
    aiBehaviour: str | None = None                          # 10-value engine enum [metadata]
    barkGroup: str | None = None
    tags: list[str] = field(default_factory=list)
    spawnWith: list[str] = field(default_factory=list)
    immuneTo: list[str] = field(default_factory=list)
    damageModifiers: list[DamageModifier] = field(default_factory=list)
    portrait: str | None = None
    defaultInteraction: str | None = None
    nameNumber: int | None = None


@dataclass
class EnemySpawn:
    at: list[int]
    piece: str
    rotation: int | None = None
    interaction: str | None = None        # inline swap [corpus]


@dataclass
class Step:
    id: str
    type: str               # "level" | "shop" [quickref]
    displayName: str
    level: str              # "LevelDefinition_*" | "custom/<scene>" [corpus, revision-2 save]
    enableAiDirector: bool
    friendlyArea: bool
    heroSpawns: list[list[int]] = field(default_factory=list)
    enemies: list[EnemySpawn] = field(default_factory=list)
    autoSpawns: dict | None = None
    exitCriterion: str | None = None        # observed: "keyAndNoEnemiesNear" [corpus]
    encountersFile: str | None = None
    shopSlots: list[str] = field(default_factory=list)


@dataclass
class Scenario:
    id: str
    displayName: str
    description: str
    mapPos: dict            # {x: float, y: float}
    markerKind: str
    markerIcon: str
    previewImage: str | None = None
    unlockRequirements: list[dict] = field(default_factory=list)
    disableScenarioWhenFlagsAreSet: list[str] = field(default_factory=list)
    steps: list[Step] = field(default_factory=list)


@dataclass
class QuestObjective:
    type: str               # "Flag" | "KillEnemies" [corpus]
    text: str
    count: int
    appendsProgressToText: bool | None = None
    flag: str | None = None
    scenarios: list[str] | None = None
    completableInAnyScenario: bool | None = None


@dataclass
class Quest:
    id: str                 # "quest_N" [corpus]
    questType: str          # "MainQuest" | "SideQuest"
    questName: str
    questDescription: str
    objectiveGroups: list[dict] = field(default_factory=list)
    completionActions: list[dict] = field(default_factory=list)


@dataclass
class Campaign:
    schemaVersion: int
    guid: str
    revision: int
    displayName: str
    description: str
    language: str
    loadingScreen: str
    mapScene: str
    launchSettings: list[LaunchSetting] = field(default_factory=list)
    flags: list[FlagDef] = field(default_factory=list)
    quests: list[Quest] = field(default_factory=list)
    enemyLists: list[dict] = field(default_factory=list)   # observed shape, keep raw for v1
    pieces: list[Piece] = field(default_factory=list)
    scenes: list[SceneEntry] = field(default_factory=list)
    scenarios: list[Scenario] = field(default_factory=list)
    piece_ids: set[str] = field(default_factory=set)
    flag_ids: set[str] = field(default_factory=set)
    scene_names: set[str] = field(default_factory=set)

    def custom_level_names(self) -> set[str]:
        return self.scene_names


def parse_campaign(d: dict, path: str, probs: _Problems) -> Campaign:
    # E4 [editor Problems panel Dec 27]: step displayNames must be unique
    # within a scenario ("Another Encounter in this Location has the same
    # name") and the campaign description has a 300-char bound (310/300).

    """Structural parse of the manifest; every finding lands in probs with loader-style paths."""
    c = Campaign(
        schemaVersion=-1, guid="", revision=-1, displayName="", description="",
        language="", loadingScreen="", mapScene="",
    )

    c.schemaVersion = int(_need_num(d, "schemaVersion", path, probs) or -1)
    c.revision = int(_need_num(d, "revision", path, probs, required=False) or -1)
    guid = _need_str(d, "guid", path, probs) or ""
    if not HEX32.fullmatch(guid):
        probs.error(path, f"guid must be 32 lowercase hex chars, got {guid!r}")
    else:
        c.guid = guid
    c.displayName = _need_str(d, "displayName", path, probs) or ""
    c.description = _need_str(d, "description", path, probs) or ""
    if len(c.description) > 300:
        probs.error(path, f"description is {len(c.description)} chars (editor bound 300)")
    c.language = _need_str(d, "language", path, probs) or ""
    c.loadingScreen = _need_str(d, "loadingScreen", path, probs) or ""
    c.mapScene = _need_str(d, "mapScene", path, probs) or ""

    for ls in _need_list(d, "launchSettings", path, probs) or []:
        p = f"{path} launchSettings[{ls}]"
        c.launchSettings.append(LaunchSetting(
            displayName=_need_str(ls, "displayName", p, probs) or "",
            sortOrder=int(_need_num(ls, "sortOrder", p, probs) or 0)))

    for i, fl in enumerate(_need_list(d, "flags", path, probs, required=False) or []):
        p = f"{path} [flags[{i}]]"
        scope = _need_str(fl, "scope", p, probs) or "Campaign"
        if scope not in ("Campaign", "ScenarioStep", "Scenario"):
            probs.warn(p, f"unobserved flag scope {scope!r}")
        fid = _need_str(fl, "id", p, probs) or ""
        c.flag_ids.add(fid)
        c.flags.append(FlagDef(fid, _need_str(fl, "displayName", p, probs) or "",
                               scope, _need_str(fl, "description", p, probs, required=False) or ""))

    for q in _need_list(d, "quests", path, probs, required=False) or []:
        p = f"{path} [quests[{q.get('id') or '?'}]]"
        qtype = _need_str(q, "questType", p, probs) or ""
        if qtype not in ("MainQuest", "SideQuest"):
            probs.warn(p, f"unobserved questType {qtype!r}")
        c.quests.append(Quest(
            id=_need_str(q, "id", p, probs) or "",
            questType=qtype,
            questName=_need_str(q, "questName", p, probs) or "",
            questDescription=_need_str(q, "questDescription", p, probs) or "",
            objectiveGroups=_need_list(q, "objectiveGroups", p, probs, required=False) or [],
            completionActions=_need_list(q, "completionActions", p, probs, required=False) or []))

    c.enemyLists = _need_list(d, "enemyLists", path, probs, required=False) or []
    c.enemyListsShown = d.get("enemyListsShown")

    for i, pi in enumerate(_need_list(d, "pieces", path, probs, required=False) or []):
        p = f"{path} [pieces[{pi.get('id') or i}]]"
        kind = _need_str(pi, "kind", p, probs) or "interactable"
        if kind not in ("interactable", "creature"):
            probs.warn(p, f"unobserved piece kind {kind!r}")
        piece = Piece(
            id=_need_str(pi, "id", p, probs) or "",
            displayName=_need_str(pi, "displayName", p, probs) or "",
            kind=kind,
            preset=_need_str(pi, "preset", p, probs, required=False),
            view=_need_str(pi, "view", p, probs) or "",
            size=_need_str(pi, "size", p, probs, required=False),
            showBaseplate=bool(_need_bool(pi, "showBaseplate", p, probs)),
            visualScale=float(_need_num(pi, "visualScale", p, probs) or 1.0),
            hp=None if _need_num(pi, "hp", p, probs, required=False) is None
            else int(_need_num(pi, "hp", p, probs, required=False)),
            attack=None if _need_num(pi, "attack", p, probs, required=False) is None
            else int(_need_num(pi, "attack", p, probs, required=False)),
            movementRange=None if _need_num(pi, "movementRange", p, probs, required=False) is None
            else int(_need_num(pi, "movementRange", p, probs, required=False)),
            interactionFile=_need_str(pi, "interactionFile", p, probs, required=False),
            cards=list(_need_list(pi, "cards", p, probs, required=False) or []),
            meleeAttack=_need_str(pi, "meleeAttack", p, probs, required=False),
            aiBehaviour=_need_str(pi, "aiBehaviour", p, probs, required=False),
            barkGroup=_need_str(pi, "barkGroup", p, probs, required=False),
            tags=list(_need_list(pi, "tags", p, probs, required=False) or []),
            spawnWith=list(_need_list(pi, "spawnWith", p, probs, required=False) or []),
            immuneTo=list(_need_list(pi, "immuneTo", p, probs, required=False) or []),
            damageModifiers=[DamageModifier(type=str(m.get("type")),
                                            multiplier=float(m.get("multiplier", 1)))
                             for m in _need_list(pi, "damageModifiers", p, probs, required=False) or []],
            portrait=_need_str(pi, "portrait", p, probs, required=False),
            defaultInteraction=_need_str(pi, "defaultInteraction", p, probs, required=False),
            nameNumber=None if _need_num(pi, "nameNumber", p, probs, required=False) is None
            else int(_need_num(pi, "nameNumber", p, probs, required=False)),
        )
        if piece.kind == "interactable" and not piece.interactionFile:
            probs.error(p, "interactable without interactionFile")
        c.piece_ids.add(piece.id)
        c.pieces.append(piece)

    scenes_raw = _need_list(d, "scenes", path, probs, required=False) or []
    for sc in scenes_raw:
        p = f"{path} [scenes[{sc.get('file') or '?'}]]"
        scene = SceneEntry(
            version=int(_need_num(sc, "version", p, probs) or 0),
            file=_need_str(sc, "file", p, probs) or "",
            sizeX=int(_need_num(sc, "sizeX", p, probs) or 0),
            sizeY=int(_need_num(sc, "sizeY", p, probs) or 0),
        )
        c.scenes.append(scene)

    for sc in _need_list(d, "scenarios", path, probs) or []:
        sp = f"{path} [scenarios[{sc.get('id') or '?'}]]"
        mk = _need_str(sc, "markerKind", sp, probs) or "mainQuest"
        if mk not in V.MARKER_KINDS:
            probs.warn(sp, f"unobserved markerKind {mk!r} (only {sorted(V.MARKER_KINDS)} observed)")
        icon = _need_str(sc, "markerIcon", sp, probs) or ""
        if not (icon.startswith("MapMarkersIcon_") or icon.startswith("icon_")):
            probs.warn(sp, f"markerIcon {icon!r} does not start with MapMarkersIcon_ or icon_")
        scenario = Scenario(
            id=_need_str(sc, "id", sp, probs) or "",
            displayName=_need_str(sc, "displayName", sp, probs) or "",
            description=_need_str(sc, "description", sp, probs) or "",
            mapPos=_need_mappos(sc, sp, probs),
            markerKind=mk, markerIcon=icon,
            previewImage=_need_str(sc, "previewImage", sp, probs, required=False),
            unlockRequirements=list(_need_list(sc, "unlockRequirements", sp, probs, required=False) or []),
            disableScenarioWhenFlagsAreSet=list(
                sc.get("disableScenarioWhenFlagsAreSet") or []),
        )
        for st in _need_list(sc, "steps", sp, probs) or []:
            scenario.steps.append(parse_step(st, f"{sp} › {st.get('id') or '?'} (level)", probs))
        # E4: step displayNames must be unique within a scenario — the editor
        # flags repeats as duplicate locations ("Another Encounter in this
        # Location has the same name") [Galath Problems panel Dec 27]
        seen_names = {}
        for st in scenario.steps:
            dn = st.displayName
            seen_names[dn] = seen_names.get(dn, 0) + 1
        for dn, n in seen_names.items():
            if n > 1:
                probs.error(sp, f"{n} steps named {dn!r} — give each location "
                               "its own name (editor duplicate-location warning)")
        c.scenarios.append(scenario)
    return c


def _need_mappos(sc: dict, sp: str, probs: _Problems) -> dict:
    mp = sc.get("mapPos")
    if not isinstance(mp, dict):
        probs.error(sp, "mapPos {x,y} is required")
        return {"x": 0.0, "y": 0.0}
    x, y = mp.get("x"), mp.get("y")
    if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
        probs.error(sp, "mapPos must carry numeric x and y")
    return {"x": float(x or 0), "y": float(y or 0)}


def _check_hero_cell(hs: list, path: str, probs: _Problems) -> list[int] | None:
    if (isinstance(hs, list) and len(hs) == 2
            and all(isinstance(n, int) for n in hs)):
        return [int(hs[0]), int(hs[1])]
    probs.error(path, f"heroSpawn must be [x, y] ints, got {hs!r}")
    return None


def parse_step(sd: dict, path: str, probs: _Problems) -> Step:
    stype = _need_str(sd, "type", path, probs) or "level"
    if stype not in ("level", "shop"):
        probs.warn(path, f"unobserved step type {stype!r} (level/shop observed)")
    step = Step(
        id=_need_str(sd, "id", path, probs) or "",
        type=stype,
        displayName=_need_str(sd, "displayName", path, probs) or "",
        level=_need_str(sd, "level", path, probs, required=(stype == "level")),
        enableAiDirector=bool(_need_bool(sd, "enableAiDirector", path, probs)),
        friendlyArea=bool(_need_bool(sd, "friendlyArea", path, probs,
                                     required=(stype == "level"))),
        autoSpawns=sd.get("autoSpawns"),
        exitCriterion=_need_str(sd, "exitCriterion", path, probs, required=False),
        encountersFile=_need_str(sd, "encountersFile", path, probs, required=False),
    )
    if stype == "shop":
        # shop UI step [editor corpus Dec 26]: shop.slots[kind]; no level/spawn/encountersFile
        slots = (sd.get("shop") or {}).get("slots") or []
        step.shopSlots = [str(sl.get("kind") or "?") for sl in slots]
        for kind in step.shopSlots:
            if kind not in ("class", "potion", "general"):
                probs.warn(path, f"unobserved shop slot kind {kind!r}")
        return step
    spawn = sd.get("spawn") or {}
    static = spawn.get("static") if isinstance(spawn, dict) else None
    if static is None:
        probs.error(path, "step has no spawn.static block")
        return step
    hero_raw = static.get("heroSpawns") or []
    for hs in hero_raw:
        pair = _check_hero_cell(hs, path, probs)
        if pair:
            step.heroSpawns.append(pair)
    for es in static.get("enemies") or []:
        ep = f"{path} piece {es.get('piece') or '?'}"
        at = es.get("at")
        if not (isinstance(at, list) and len(at) == 2 and all(isinstance(n, int) for n in at)):
            probs.error(ep, f"piece placement 'at' must be [x, y] ints, got {at!r}")
            continue
        rot = es.get("rotation")
        if rot is not None and (not isinstance(rot, int) or rot % 45 != 0 or not 0 <= rot < 360):
            probs.warn(ep, f"rotation {rot!r} unusual (corpus shows 0..315 in 45-degree steps)")
        step.enemies.append(EnemySpawn(
            at=[int(at[0]), int(at[1])],
            piece=str(es.get("piece") or ""),
            rotation=rot,
            interaction=es.get("interaction"),
        ))
    return step
