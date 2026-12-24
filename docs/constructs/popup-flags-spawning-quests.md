# Constructs: popup / flags / spawnPiece / quests (evidence tier: corpus ×24 encounters)

## popup
`popup { page(text: "..."); }` — text supports \n escapes; optional `speaker:`; party votes `popup(vote: party)`. Shop pattern: options gated by gold (`requires: gold, gold: 250, goldComparison: EqualOrGreaterThan, goldOwner: Hero, showWhenLocked: true`), ability checks `option(text: ..., check: ability, ability: Charisma, dc: 8) {...} else {...}`, looping back via `goto _popupN;`.

## flags (state)
Declared in campaign.yaml with scope (Campaign = persists; ScenarioStep = per-level). Set/unset from .enc: `flags(set: [X]); flags(unset: [Y]);` — read by `if flags(flags: [X])`, quest objectives, and scenario unlockRequirements. **Convention: a quest becomes startable only when an encounter calls `startQuest(quest: quest_N)`; chain via `completionActions: [{type: StartQuest, set: true, quest}]` on completion.** Every flag referenced anywhere must be defined in campaign.yaml — the editor's loader names exactly the failing references. [corpus + log]

## spawnPiece / spawnInteractable
`spawnPiece(vfx: VFXD_Impact_SmokeBomb) { spawn(piece: X, at: [x,y], facing: fixed, rotation: 90); }` — optional `id:` (inline actor label), `team: Neutral`, `spawnDelay:`. `spawnInteractable(id: Scroll, piece: piece_10, at: [...], interaction: <encounterName>)` swaps custom interactions. Piece ids quoted when starting with a digit (`piece: "2x2Exit"`).

## quests
Two quest types, objective groups (stages) with Flag/KillEnemies objectives and templated progress `{count}/{targetCount}`; completion chains via completionActions (StartQuest). Quest text should reference flags that exist — see flags warning above.
