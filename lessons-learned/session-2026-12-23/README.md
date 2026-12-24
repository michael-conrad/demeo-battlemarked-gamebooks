# Session 2026-12-23 — lesson catalog

## L1 — agent-authored text round-trips fully (reference lesson; consumed by promotion into docs/deployment.md)
Agent-edited campaign folder (RT_Test_1): the game loaded it, migrated schemaVersion 19→24, recomputed signature fields, re-saved — with the agent's dialogue text intact. Signature fields are game-maintained attestation, not a tamper gate.
ground: feasibility research card 2026-12-22-demeo-dd-battlemarked-agent-editor-feasibility (opencode-config store, research-cards/) + in-editor confirmation 2026-12-23.

## L2 — editor UI advisories do not reach Player.log (process lesson; informs tooling)
Load-fatal validation appears in Player.log with exact per-node references; advisory warnings (non-startable quests, piece placement collisions) appear only in the editor UI. Authoring loops cannot rely on the log alone: quest-start conventions and per-level placement tables are needed (quests: startQuest() + completionActions).
ground: feasibility card next_step + this session's prototype fixes.

## L3 — leave no background shells in dispatched sub-agents (process lesson; ground = this session's record)
A sub-agent completing its deliverable while a spawned-but-unawaited probe still runs holds the dispatch slot open. Dispatch prompts and close-outs carry an explicit "no background shells / close browser sessions" clause.
ground: session record 2026-12-23 (deep-research dispatch cleanup); stated as a session-ground lesson — no research card exists for it yet.
status: open (candidate for the dispatch prompt template convention at next authoring-loop work)
