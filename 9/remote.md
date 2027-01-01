# [SPEC] Capture the 2027-01-01 castle reference update — Ruine_Drachenstein_German corpus re-sync + redeploy

## 1. Intent and Executive Summary

**Problem Statement.** The community author of the byte-fidelity reference book
`Ruine_Drachenstein_German` shipped a revised version of the castle campaign on
2027-01-01 (downloaded as `books/Ruine_Drachenstein_German.zip`; campaign
revision 21 → 58). The repo's committed corpus copy (spec'd 2026-12-29, lessons
L46) is stale against it. Because the corpus is committed byte-fidelity
evidence, the update must be absorbed **wholesale** (the standing absorb rule,
AGENTS.md) — never patched by hand — then re-validated, re-deployed to the live
instance byte-identically, and re-provenance-annotated (the per-book README's
expected validator counts).

**Deliverables (all landed and verified on the instance before this spec; this
spec + PR capture the work on `main`).**

1. **Corpus absorb**: the downloaded zip's `Ruine_Drachenstein_German/` tree
   replaces the tracked book folder exactly (content diff below), except the
   repo-owned `README.md`.
2. **Provenance update**: `books/Ruine_Drachenstein_German/README.md`
   validation counts re-recorded (116 errors / 13 notes; was 121 / 21).
3. **Session lessons**: `lessons-learned/session-2027-01-01/` — the
   downloaded-zip absorb flow (downloaded reference ≠ instance editor save),
   the count delta, and the shipped-LF/CRLF nuance.
4. **Deploy + byte-fidelity proof**: `tools/deploy_books.py
   Ruine_Drachenstein_German`; `diff -r` repo ↔ instance byte-identical.

## 2. What changed in the reference (diff census)

- `levels/Dragon_Castle.lvl` — rebuilt (149,336 → 162,055 bytes; the castle map
  itself, the headline of the update).
- `encounters/scenario_4.level_{1,2,3}.enc` — the scenario's encounter scripts
  re-split and reworked across **all three** levels (level_2 and level_3
  encounters are new content; level_1 reworked in place).
- `encounters/pieces/piece_3.enc` — reworked (1,473 bytes); `piece_{5,6,9,10}`
  — re-serialized/metadata churn.
- `campaign.yaml` — revision 21 → 58, metadata refresh; new step `level_6`
  ("Shop 3", a trailing third shop); enemy stat fixes (hp 25→35, `immuneTo:
  Stunned`, `GlyphOfWarding` added, `Shovable` removed, new `flag_4` "tot check"
  ScenarioStep scope, one interaction `interactionUses: once`, a spawn
  coordinate tweak, a rotation tweak).
- Unchanged: `levels/{Wald,Dungeon,Level_1}.lvl`, all step ids, level names,
  campaign `displayName`, and — critically — the **campaign `guid`
  (7986d5da…)** is unchanged, so existing in-game save/progress keys stay
  valid against the loaded guid (the guid the live game logged).

## 3. Procedure (the downloaded-zip absorb flow)

Standing rule (spec #7) covers instance ↔ repo for editor saves. A downloaded
reference update flows **downloaded zip → repo → deploy**:

1. Absorb the zip's book tree wholesale over `books/<Book>/` — keep
   `README.md`; never merge the corpus by hand; **no repair** (byte-fidelity:
   its validator findings are the expected mirror of the author's panel).
2. `python3 tools/validate_book.py books/<Book>` — expected family of findings
   (no-name events, else blocks, unproven statements, required-metadata gaps).
3. Update the README's recorded counts.
4. `python3 tools/deploy_books.py <Book>`; prove bytes with `diff -r`
   (excluding README).
5. Leave the source zip untracked in `books/` (stray-zip convention; the
   validator's dir scan ignores it; `.gitattributes` already declares
   `books/*.zip binary` if it is ever promoted).

## 4. Verification evidence

- `validate_book books/Ruine_Drachenstein_German`: **116 errors / 13
  warnings-notes** (was 121 / 21 at spec time) — byte-fidelity debt, not repair
  targets.
- Deployment: `deployed: Ruine_Drachenstein_German`; `diff -r --exclude=README.md
  books/Ruine_Drachenstein_German ~/Documents/Battlemarked/Campaigns/…`
  byte-identical (exit 0).
- `verify_campaigns.py`: last game load **9 loaded, 0 failed** (guid
  7986d5da… loads green) — but this is the *pre-deploy* load. In-game
  reload/restart required before the updated map is exercised; re-run
  verify + eyeball the editor Problems panel after.

## 5. Requirements

- **R-1** — Corpus files byte-identical to the downloaded zip's book tree
  (README excepted); no merge or repair of corpus content.
- **R-2** — README count section re-recorded with both timestamps (spec-time
  121/21 preserved as history; 2027-01-01 update 116/13 stated as expected).
- **R-3** — Live instance copy redeployed from the absorbed repo book and
  proven byte-identical.
- **R-4** — Source zip stays untracked stray artifact in `books/`.
- **R-5** — Session lessons file records the downloaded-zip absorb flow and the
  shipped-LF/CRLF nuance (new `.enc` files ship LF; `.gitattributes` contract
  rewrites to CRLF on next touch — loader-harmless; contract, not zip-exact
  bytes, is canonical for the worktree).
- **R-6** — (Open) in-game reload + `verify_campaigns.py` re-run; the updated
  `Dragon_Castle` board exercised on screen. This is user-side and remains the
  completing condition for closing this spec.

## 6. Out of scope

- Any content repair in the reference book (byte-fidelity, spec #7 R-12).
- `Dragon_Castle_2` and other session-read-absent books remain lessons-cited
  only; never in-repo corpus.
- The campaign-structure question (linear step chain, no skip gates) is
  recorded in lessons; no engine-side work.

## 7. Completion gate

R-1..R-5 land via the referenced PR; spec closes once R-6's in-game reload
verifies the new board loads and renders (evidence appended to the record on
`issues-data`).
