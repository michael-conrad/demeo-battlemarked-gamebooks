# encounters (.enc) — trigger + statement quickref (evidence tier: corpus×4 + metadata)

Grammar: `encounter <Name> ["<Display>"] on <trigger>(args) { ... }` — graph-node serialization; every node line carries a trailing `// @x,y` editor coordinate comment (round-trips with the editor's graph), plus `goto _labelN;` labels (auto-named `_<firstStatement><nodeIndex>`), `@hidden`, block `else`.

## Triggers (7)
`on startRound(round: N)` · `on repeatingRound(round: N, every: M)` · `on allEnemiesDead(round: N)` · `on tileEntered(round: N, tiles: [[x,y]])` · `on endOfStep(round: N)` (internal ENCOUNTER_ENDS) · `on interact()` · `on custom` (spelling/args unexercised — open question)

## Statements (42-token table; 32 exercised in corpus)
alwaysJump · assignActorId · campaignComplete · addInteraction · removeInteraction · clearLevelForCutscene · comment · conditionalFlags/conditionalRandom/conditionalRoundsPassed/conditionalPiecesOnBoard (branch nodes carrying branchTo + CountComparison) · cutsceneDialogue · despawnEnemies · despawnEnemiesOfType · despawnPiece (grantExp) · openDoor/closeDoor · faceEachOther · facePieces · flags (set/unset) · giveCard · giveGold · group · movePieces (teleport, waypoint lists) · parallel (lane [timeOffset]) · playPieceAnimation (PTL_*) · setPiecePose · playVfx (VFXD_*) · popup (page/vote/option) · removeCard · removeGold · removeTileEffect · setFreeVision · spawnInteractable (interaction:) · spawnPiece · spawnTileEffect (tile) · startQuest · apply/removeStatusEffects · goToNextStep · goToWorldMap · triggerEncounter · wait · end; · goto/else

## Conditions + comparisons
flags(flags: [..]) · piecesOnBoard(piece:, comparison:) · NumberOfPiecesOnTeam · roundsPassed · random(chancePercent: N) — with CountComparison {AtLeast, AtMost, Exactly, MoreThan, FewerThan}; gold checks (goldComparison EqualOrLessThan/EqualOrGreaterThan, goldOwner); popup option checks (requires: gold, gold:, goldComparison:, goldOwner:, showWhenLocked:) and ability checks (check: ability, ability:, dc:), cardCheck/cardPresence, statusEffectCheck/statusEffectPresence, flagCheck/flagState. **No HP/distance/roll-dice conditions in the DSL.** [metadata]
