# campaign.yaml — manifest schema (evidence tier: corpus×7 + metadata)

Corpus provenance: 4 earlier campaigns + the two **committed community reference
books** (Dungeon_Master_Class, Ruine_Drachenstein_German — byte-fidelity; see their
READMEs). This repo's generated book and probes are NOT reference evidence:
observations from them are probe-only, never proof of engine behavior.

```yaml
schemaVersion: 24        # int; observed migration 19 -> 24 by the game on load [log]
guid: <32-hex>           # campaign identity [corpus]
revision: int            # bumped by editor save [corpus]
lastEditedBy: <hash>     # recomputed by the game; NOT a tamper gate [corpus]
lastEditedBySignature: <hash>
displayName, description, language   # language: de observed (Ruine) — ids stay ASCII, prose localizes
illustration: Campaign_1_Embers_Of_Chaos_0   # title-art card [DMC]
loadingScreen: Campaign_1_Embers_Of_Chaos_0
mapScene: Assets/RG/Scenes/...   # overworld map scene [corpus]
launchSettings: [{displayName, sortOrder}]
flags: [{id, displayName, scope: Campaign|ScenarioStep|Scenario, description}]  # Scenario scope [DMC]
quests: [{id: quest_N, questType: MainQuest|SideQuest, questName,
          objectiveGroups: [{id, objectives: [{type: Flag|KillEnemies, text, count,
            appendsProgressToText, flag, scenarios?, completableInAnyScenario?}]}],
          completionActions?: [{type: StartQuest, set: true, quest}]}]
enemyLists: [{id, displayName, amount,
              veryCommon/common/uncommon/rare: {spawnCards: int, enemies: [ids]}}]
              # tier keys are LOWERCASE [Ruine corpus]; amount = roster size
pieces: [{id: piece_N, displayName, nameNumber?, kind: interactable|creature|hero?,
          preset: character|object, overrideStats/overrideCards: false, view,
          size: Tiny|Small|Medium|Large, showBaseplate, visualScale, hp, attack,
          movementRange, interactionFile (interactables),
          cards/meleeAttack/aiBehaviour/barkGroup/tags/spawnWith/immuneTo/
            damageModifiers (creatures; damageModifiers multipliers can be negative,
            e.g. Lightning: -1 [DMC]), portrait, species?, backstory?, customClass?,
          loot?, defaultInteraction?, npcEncounter?}]
scenarios: [{id: scenario_N, displayName, description, mapPos {x,y}, mapRot?,   # mapRot [DMC]
             markerKind: mainQuest|sideQuest|dungeon,                           # [DMC]
             markerIcon: MapMarkersIcon_* or icon_* (both forms in corpus),
             previewImage?, unlockRequirements: [{flags, check: All|Any, negate}],
             disableScenarioWhenFlagsAreSet?, steps}]
scenes: [{version, file: levels/<Name>.lvl, sizeX, sizeY}]   # editor-built level inventory (see levels-lvl.md)
steps: [{id, type: level|shop, displayName, level: LevelDefinition_* | custom/<SceneName>,
         music?, ambience?,           # per-step audio [DMC]
         enableAiDirector, friendlyArea,
         spawn {static {heroSpawns, enemies: [{at, piece, rotation, interaction?,
             id?,                       # named instance id [DMC]
             custom? {visualScale, hp, attack, movementRange,
               overrideStatusEffects, spawnWith, ...}}]}},   # per-instance overrides [Ruine]
         autoSpawns {enabled, enemyList, randomPois?, poiAmounts?},
         exitCriterion?: noEnemiesNear|keyAndNoEnemiesNear|...,   # [DMC+Ruine]
         encountersFile}]
steps[type=shop]: {id, displayName, shop: {slots: [{kind: class|potion|general}]}}
                   # no level/spawn/encountersFile [DMC+Ruine]
```

Observed game-side behavior: the editor rewrites metadata on load/save (schema migration, revision bump, fresh guid/signature for duplicate-name copies) — parse structurally, never trust guid/displayName stability. [log]

Step→scene wiring is **proven**: user scenes wire as `level: custom/<SceneName>` (bare names fail validation, "no Level called …"); engine levels keep `LevelDefinition_*` in the same field; both forms coexist in one task list. [corpus + log]
