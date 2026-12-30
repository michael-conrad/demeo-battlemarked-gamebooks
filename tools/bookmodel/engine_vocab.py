"""Engine vocabularies observed in the corpus/metadata (single source for validation).

Every entry carries its evidence tier in the comment. Items unknown to this file
produce warnings, never hard errors — the catalogs may grow with game updates.
"""

# Statement + trigger vocabulary — docs/quickref/encounters-dsl.md
# (corpus×4 + the 24-encounter corpus behind constructs docs; L5 strings pass)
TRIGGERS: dict[str, tuple[str, ...]] = {
    # trigger -> expected arg names (order-insensitive check; names only)
    "startRound": ("round",),
    "repeatingRound": ("round", "every"),
    "allEnemiesDead": ("round",),
    "tileEntered": ("round", "tiles", "marker"),   # marker observed as None [DMC]
    "endOfStep": ("round",),
    "interact": (),
    "custom": ("round",),  # exercised ×6 in DMC (spelling + round arg); semantics unproven
}

STATEMENTS: frozenset[str] = frozenset({
    "alwaysJump", "assignActorId", "campaignComplete", "addInteraction",
    "removeInteraction", "clearLevelForCutscene", "comment", "conditionalFlags",
    "conditionalRandom", "conditionalRoundsPassed", "conditionalPiecesOnBoard",
    "cutsceneDialogue", "despawnEnemies", "despawnEnemiesOfType", "despawnPiece",
    "openDoor", "closeDoor", "faceEachOther", "facePieces", "flags", "giveCard",
    "giveGold", "group", "movePieces", "parallel", "playPieceAnimation", "setPiecePose",
    "playVfx", "popup", "removeCard", "removeGold", "removeTileEffect", "setFreeVision",
    "spawnInteractable", "spawnPiece", "spawnTileEffect", "startQuest",
    "applyStatusEffects", "removeStatusEffects", "goToNextStep", "goToWorldMap",
    "triggerEncounter", "wait", "end", "goto",
    # sub-statement forms inside blocks [corpus]
    "page", "option", "lane", "move", "spawn",
})

CONDITION_STATEMENTS: frozenset[str] = frozenset({
    # `if <cond>(args) …` condition heads [quickref: conditions + comparisons]
    "flags", "roundsPassed", "random", "piecesOnBoard", "NumberOfPiecesOnTeam",
    "conditionalFlags", "conditionalRandom", "conditionalRoundsPassed",
    "conditionalPiecesOnBoard", "goldCheck", "cardCheck", "statusEffectCheck",
    "flagCheck",
})

# Block-styled statements (name { ... }) observed in corpus
BLOCK_STATEMENTS: frozenset[str] = frozenset({
    "popup", "group", "movePieces", "parallel", "spawnPiece", "spawnInteractable",
    "if",  # editor-normalized conditional block (corpus, revision-2 save)
})

# Engine piece ids that appear directly in spawns without a `pieces:` entry
# (corpus: sample campaigns + book corpus)
BUILTIN_PIECES: frozenset[str] = frozenset({
    "2x2Exit", "Door2U", "DefaultHealingFountain", "Chest", "DireWolf", "Wolf", "MimicHidden",
    "LavaProp", "WaterProp", "ExplosiveProp", "PoisonProp", "IceProp",
    "PileOfBones_Fighter", "MagmaMephit", "SkeletonArcher", "SkeletonFighter",
    "LesserEarthElemental", "FireSnake", "FireSnakeEgg", "Rat", "Salamander",
    "SmokeMephit",
    # observed in shipped community books (Ruine_Drachenstein_German / Dungeon_
    # Master_Class, Dec 29) — same provenance class as 2x2Exit (Fort Bab):
    # shipped-working books, not in global-metadata; panel wins on conflict.
    "1x1Exit", "RatsNest", "OilBarrel", "MimicActive", "GuardianOfFaith",
    "Bear", "Troll", "HelmedHorror", "GoblinFighter", "GoblinBrawler",
    "HobgoblinBrawler", "HobgoblinWolfKeeper", "PoisonMushroom", "PotionRack",
    # second pass, same sources: known families extend (PileOfBones_*,
    # Kobold_*, element/prop props) — DMC + Ruine shipped spawns.
    "PileOfBones_Mage", "PileOfBones_Archer", "KoboldArcher", "KoboldCasterB",
    "Kobold_Melee", "KoboldTrapper", "SkeletonMage", "Barricade",
    "AcidProp", "VortexProp",
})

# User-level kits — metadata strings (kit:PlebDungeon … kit:PlebYthryn)
KITS: frozenset[str] = frozenset({
    "PlebDungeon", "PlebDungeonMossy", "PlebDungeonOfDeath", "PlebFrostkeep",
    "PlebHotenow", "PlebTowerOfTwilight", "PlebYthryn",
})

# Ground textures — metadata strings pass (L5); partial catalog, unknowns warn
GROUND_TEXTURES: frozenset[str] = frozenset({
    "grass_01", "grass_01d", "grass_01d_forest", "grass_01d_meadow", "grass_01e",
    "grass_01e_dungeon_mossy", "grass_01e_mossy_stone", "grass_01e_ruins",
    "grass_02", "grass_02b", "grass_02b_meadow", "grass_02b_tundra",
    "grass_03_heather_blobs", "grass_04", "grass_04_flagstones", "grass_04_highland",
    "grass_04_marsh", "grass_04_marsh_2", "grass_04_moor", "grass_04_moor_2",
    "dirt_01", "dirt_01_mossy_stone", "dirt_01_mud", "dirt_01_mud_2", "dirt_01a",
    "dirt_02", "dirt_03a", "dirt_03a_dungeon", "dirt_03a_stone", "dirt_04a",
    "dirt_04a_marsh", "dirt_dungeon_of_death", "dirt_hotenow", "dirt_hotenow_cursed_rock",
    "dirt_hotenow_cursed_rock_2", "dirt_hotenow_hotenow", "dirt_path_icy_01",
    "dirt_path_snowy_01", "dirt_rocky_big", "dirt_rocky_small", "dungeon_floor",
    "dungeon_floor_dungeon", "dungeon_floor_dungeon_mossy", "dungeon_floor_dungeon_of_death",
    "dungeon_floor_hotenow", "stone", "flagstones", "forest_grass_no_grid",
    "forest_grass_no_grid_ruins", "forest_grass_no_grid_ruins_2", "limbo_ground",
    "limbo_ground_cracks", "mud_01", "mud_01_mossy_stone", "mud_01_mud",
    "mud_01_mud_2", "mud_01a", "mossy_stone", "mud_01_mud",
    # committed reference corpus (DMC/Ruine)
    "stone_ground_moss_aitw", "snow_dirty_01",
})

# Observed marker vocabularies (corpus: sample campaigns + the committed reference
# books DMC/Ruine — markerKinds dungeon/sideQuest proven there; our generated books
# contribute nothing here)
MARKER_KINDS = {"mainQuest", "sideQuest", "dungeon"}
SCENE_VERSION = 13                      # observed .lvl "version"; loader gates on format version
SCENE_MIN_SIZE, SCENE_MAX_SIZE = 3, 128  # loader-enforced per axis [log: size probe]

# Engine LevelDefinition_* boards with observed playable extents [x_min, x_max, y_min, y_max]
# — from corpus spawn/piece placements that demonstrably load (loader + in-game render).
# Exact board dims are unknown; coords outside the observed window WARN, not fail.
ENGINE_LEVEL_EXTENTS: dict[str, tuple[int, int, int, int]] = {
    "LevelDefinition_C99_01_BasicTutorial": (5, 33, 5, 33),
    "LevelDefinition_C01_02_EmeraldTavern": (8, 33, 8, 33),
    "LevelDefinition_C01_00_ForestRoad_01a": (5, 36, 8, 26),
    "LevelDefinition_C01_01_AmbushInTheWoods": (10, 33, 8, 30),
    "LevelDefinition_C01_08_EmeraldTavern_Night": (8, 33, 8, 33),
    "LevelDefinition_C01_09_Hotenow_10": (5, 33, 5, 33),
    "LevelDefinition_C01_OD_05b_SecretPortal_Boss": (8, 30, 5, 28),
}
