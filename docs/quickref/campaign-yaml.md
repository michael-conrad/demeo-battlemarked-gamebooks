# campaign.yaml — manifest schema (evidence tier: corpus×4 + metadata)

```yaml
schemaVersion: 24        # int; observed migration 19 -> 24 by the game on load [log]
guid: <32-hex>           # campaign identity [corpus]
revision: int            # bumped by editor save [corpus]
lastEditedBy: <hash>     # recomputed by the game; NOT a tamper gate [corpus]
lastEditedBySignature: <hash>
displayName, description, language
loadingScreen: Campaign_1_Embers_Of_Chaos_0
mapScene: Assets/RG/Scenes/...   # overworld map scene [corpus]
launchSettings: [{displayName, sortOrder}]
flags: [{id, displayName, scope: Campaign|ScenarioStep, description}]
quests: [{id: quest_N, questType: MainQuest|SideQuest, questName,
          objectiveGroups: [{id, objectives: [{type: Flag|KillEnemies, text, count,
            appendsProgressToText, flag, scenarios?, completableInAnyScenario?}]}],
          completionActions?: [{type: StartQuest, set: true, quest}]}]
enemyLists: [{id, rarity tiers VeryCommon/Common/Uncommon/Rare, spawnCards, enemies: [ids]}]
pieces: [{id: piece_N, displayName, kind: interactable|creature|hero?, preset: character|object,
          overrideStats/overrideCards: false, view, size: Medium|Large, showBaseplate,
          visualScale, hp, attack, movementRange, interactionFile (interactables),
          cards/meleeAttack/aiBehaviour/barkGroup/tags/spawnWith/immuneTo/damageModifiers (creatures),
          portrait, species?, backstory?, customClass?, loot?, defaultInteraction?, npcEncounter?}]
scenarios: [{id: scenario_N, displayName, description, mapPos {x,y}, markerKind, markerIcon,
             previewImage?, unlockRequirements: [{flags, check: All|Any, negate}],
             disableScenarioWhenFlagsAreSet?, steps}]   # `level:` = LevelDefinition_* or user scene name (wiring under test)
scenes: [{version, file: levels/<Name>.lvl, sizeX, sizeY}]   # editor-built level inventory (see levels-lvl.md)
steps: [{id, type: level|shop, displayName, level: LevelDefinition_*,
         enableAiDirector, friendlyArea, spawn {static {heroSpawns, enemies: [{at, piece, rotation, interaction?}}},
         autoSpawns {enabled, enemyList, randomPois?, poiAmounts?}, exitCriterion?, encountersFile}]
```

Observed game-side behavior: the editor rewrites metadata on load/save (schema migration, revision bump, fresh guid/signature for duplicate-name copies) — parse structurally, never trust guid/displayName stability. [log]
