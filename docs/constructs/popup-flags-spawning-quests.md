# Constructs: popup / flags / spawnPiece / quests (evidence tier: corpus ×24 encounters + community reference corpus)

## popup
`popup { page(text: "..."); }` — text supports \n escapes; optional `speaker:`; party votes `popup(vote: party)`. Shop pattern: options gated by gold (`requires: gold, gold: 250, goldComparison: EqualOrGreaterThan, goldOwner: Hero, showWhenLocked: true`), ability checks `option(text: ..., check: ability, ability: Charisma, dc: 8) {...} else {...}`, looping back via `goto _popupN;`.

**Structural limits (loader-enforced):**
- **Page text ≤ 350 characters** — "Page 1 is 420 characters long, but the popup has room for 350. Shorten it." [editor panel]
- **Nothing may follow a popup's option chain** — the popup closes right after its options; a statement after the option/else chain breaks the loader's popup accounting ("popup has no end entries"). `page` may not trail options. Every option body AND else body must terminate with `end;` or `goto`. [log; validator E1/E2]
- **else is legal only after an option** — editor-saved files use `option(...) { } else { }`; the loader rejects else in non-option positions, but the editor graph has no else node, so else-after-option runs in-game yet shows "This Node never runs" in the editor. Corpus discipline: avoid else; use locked options + `goto`. [corpus + editor panel]

## flags (state)
Declared in campaign.yaml with scope (`Campaign` = persists; `ScenarioStep` = per-level; `Scenario` = per-scenario [DMC]). Set/unset from .enc: `flags(set: [X]); flags(unset: [Y]);` — read by `if flags(flags: [X])`, quest objectives, and scenario unlockRequirements. **Convention: a quest becomes startable only when an encounter calls `startQuest(quest: quest_N)`; chain via `completionActions: [{type: StartQuest, set: true, quest}]` on completion.** Every flag referenced anywhere must be defined in campaign.yaml — the editor's loader names exactly the failing references. [corpus + log]

## spawnPiece / spawnInteractable
`spawnPiece(vfx: VFXD_Impact_SmokeBomb) { spawn(piece: X, at: [x,y], facing: fixed, rotation: 90); }` — optional `id:` (inline actor label), `team: Neutral`, `spawnDelay:`. `spawnInteractable(id: Scroll, piece: piece_10, at: [...], interaction: <encounterName>)` swaps custom interactions. Piece ids quoted when starting with a digit (`piece: "2x2Exit"`).

**Per-spawn overrides** (campaign.yaml step `spawn.static.enemies` entries):
- `id:` names the placed instance (`id: Statue1`) [DMC].
- `custom:` overrides that instance's stats/statuses — `visualScale, hp, attack, movementRange, overrideStatusEffects: false, spawnWith: [Regeneration]` [Ruine].
- `interaction:` binds a step-level encounter name to an engine piece (`piece: 2x2Exit, interaction: LeaveCity` — the proven exit-marker pattern) [corpus].

## shop steps
`type: shop` steps carry no level/spawn/encountersFile — only
`shop: {slots: [{kind: class|potion|general}]}` (4 class + 4 potion + 4 general slots
observed in both reference books) [DMC + Ruine].

## quests
Two quest types, objective groups (stages) with Flag/KillEnemies objectives and templated progress `{count}/{targetCount}`; completion chains via completionActions (StartQuest). Quest text should reference flags that exist — see flags warning above.
