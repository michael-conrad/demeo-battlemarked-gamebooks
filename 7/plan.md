# Plan — record 7 (two-way sync + corpus incorporation)

## 1. Phases

- **P1 — record + store**: `.issues/7/` artifacts (issue.yaml, spec.md, plan.md,
  remote.md, links.yaml, comments.yaml); GitHub issue #7; push record artifacts to
  `issues-data` (`7/`); append the operative-truth amendment to record 1's spec
  (one-way posture superseded).
- **P2 — sync surfaces**: final AGENTS.md sync rule (standing rule, already drafted)
  + `docs/deployment.md` sync-procedure section (absorb → repair → validate →
  deploy-back; editor re-serialization hazards).
- **P3 — quickrefs**: campaign-yaml.md (R-4), encounters-dsl.md (R-6),
  levels-lvl.md (R-5).
- **P4 — constructs + state docs**: popup-flags-spawning-quests.md (R-7),
  open-questions.md (R-8), engine-surface.md (R-9), docs/README.md (R-10).
- **P5 — tooling catalogs**: engine_vocab.py + the warn sites in campaign.py/lvl.py
  (R-11); run validate_book before/after for SC-11's evidence transcript.
- **P6 — example hygiene**: DMC + Ruine provenance READMEs (R-3/R-12); Galath README
  re-sync; TerrainProbe description; roadmap/books.yaml.
- **P7 — PR gate**: feature branch, commit ordering, push, `gh pr create` with the
  spec pointer + SC evidence; all SCs green.

## 2. Dependency order

P1 (record first — tracker-first) → P2 (sync surfaces; the rule the docs point at)
→ P3 → P4 (docs only) → P5 (catalog edits; validated against the reference books) →
P6 → P7. P5 must run validate_book after its edits; P7 closes the loop.

## 3. Deferrals

- Sync automation/daemon: excluded per spec §2.
- Absent-corpus ingestion (Greek/Dragon_Castle_2/Dooleys/Fort_Babris): developer-supplied sources only.
- Reference-book repairs: never (R-13).
- Prop-catalog live names: outside this spec (L37/L38 track it).

## 4. Traceability

| Phase | SCs |
|-------|-----|
| P1 | SC-16 |
| P2 | SC-1, SC-2 |
| P3 | SC-4, SC-5, SC-6 |
| P4 | SC-7, SC-8, SC-9, SC-10 |
| P5 | SC-11 |
| P6 | SC-3, SC-12, SC-13, SC-14, SC-15 |
| P7 | all closures |

## 5. Verification summary

Structural instruments: content reads + grep sweeps (SC-1..SC-10, SC-12..SC-16).
Behavioral: SC-11's validate_book before/after run, diffed on the named warning
classes (markerKind, flag scope, prefab kind, marker icon, ground texture).
No test files authored; transcripts land in the PR body per the repo's
pr-validation convention. Unobserved failure modes: engine-side behavior beyond
load validation (playtesting gate, human); doc drift vs future game patches
(ecosystem-watch track).
