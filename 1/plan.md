# [PLAN] demeo-battlemarked-gamebooks#1 — repo setup implementation

## 1. Goal

Implements the approved spec `demeo-battlemarked-gamebooks#1`: the repository's full initial content — mirrored book corpus with the validated seed book, progressive-disclosure docs seed, lessons-learned infrastructure, three-track roadmap, deploy/verify/lint tooling, attribution surfaces (README/NOTICE/LICENSE), root-agnostic guarantees, and the already-begun deck + store provisioning — on feature branch `feature/1-repo-setup`, landed as a PR against `main` at the PR boundary.

## 2. Execution surface

Repository: this repo (demeo-battlemarked-gamebooks), branch `feature/1-repo-setup`. Environment facts the items depend on: the provisioned store (done — .issues/ live at workspace root, store branch pushed), the validated seed book and RT fixtures live at the game instance's per-machine Documents path (root-agnostic: tooling resolves per-machine paths at run time from environment/session facts; committed content never embeds them). Deck present via the `.opencode` submodule (tagged snapshot `1-repo-setup` already pushed and recorded).

Boundary exclusions, each with ground: no CI pipelines (spec §2 exclusion; future spec); no VR/Quest or game-binary work (spec §2); no two-way sync tooling (spec §2); no touching the instance's non-repo books (R-11; staging-directory instruments for SC-4); no Wizard/RG content beyond the disclaimer text (R-2); no store or deck content edits beyond this record's own artifacts (issue-store artifacts are the tool's surface, not repo content).

## 3. Items — one item per success criterion

- **Item P1 (SC-1+SC-3+SC-9 partial, provisioning residue) — land record + plan + store-state closure.** **Deliverable:** .issues/1/spec.md + .issues/1/audit/validation.yaml (done this item's precondition — completed in provisioning); plan.md (this artifact); the record's labels reconciled (needs-approval removed remotely and locally, approved-for-implementation added — done). **RED:** `validate-yaml` empty and `local-issues read --number demeo-battlemarked-gamebooks#1 --type all` shows spec.md present, remote_url set — fails pre-provisioning. **GREEN:** provisioning + landing (executed). **Tier marks:** no authored tests — fact checks. **Instrument:** `local-issues read` + store validator. **Guard:** store record content byte-identity with the validated body — preserved by direct copy; no other behavior at risk (fresh store).
- **Item P2 (SC-2, SC-11, SC-12 partial, SC-3) — root identity surfaces.** **Deliverable:** README.md (unofficial framing + both verbatim disclaimers + official-editor pointer), NOTICE.md (both vendors' attribution lines), LICENSE (MIT), .gitignore (store/env/pycache/tool-homes), AGENTS.md (pointer-only per deck convention). **RED:** `git ls-files` lacks all five; SC-3's sweep would already fail on any placeholder content carrying machine values. **GREEN:** author the five files. **Tier marks:** no authored tests — fact/content checks. **Instrument:** SC-2/SC-11 content reads, SC-3 sweep. **Guard:** store content untouched (tool-managed); nothing outside repo root.
- **Item P3 (SC-10) — seed book import.** **Deliverable:** books/Agent_Prototype_1/ (campaign.yaml + encounters/ incl. pieces/ — content-identical to the validated folder, churn fields per R-9 reset: revision 0, lastEditedBy/lastEditedBySignature removed). **RED:** reference-resolver run on books/Agent_Prototype_1 fails (folder absent). **GREEN:** import + metadata-churn reset. **Tier marks:** no authored tests — executed resolver instrument. **Instrument:** SC-10's resolver + content diff vs the staged folder. **Guard:** validated prototype content-identity (R-9) — the diff is the guard.
- **Item P4 (SC-15, SC-14 partial) — deploy utility.** **Deliverable:** tools/deploy_books.py — modes: named books and all tracked books; copy set derived solely from tracked book folders (books/*/campaign.yaml per git index) — out-of-set and campaign.yaml-less refusals; reports the copied set; never deletes. **RED:** SC-15's derivation check fails (no tool). **GREEN:** implement per derivation rule. **Tier marks:** smoke tier — the SC-4 staging run is the smoke class at cycle time. **Instrument:** SC-15 source read + SC-4 staging-directory executed run (both refusal classes, both modes). **Guard:** SC-4's staged pre/post comparison (no deletion).
- **Item P5 (SC-5) — verify helper.** **Deliverable:** tools/verify_campaigns.py — reads the game's Player.log (path resolved at use time via env/args), reports all three UserCampaignLoader line surfaces. **RED:** helper absent; SC-5 executes not. **GREEN:** implement. **Tier marks:** smoke tier at cycle time. **Instrument:** SC-5 executed run vs direct read. **Guard:** root-agnostic resolution (no committed machine path — SC-3 sweep re-run as rider).
- **Item P6 (SC-6) — docs seed.** **Deliverable:** docs/ layered reference: README index; quickref (schema keys, trigger table, statement table, condition/comparison tables, catalogs index); constructs/ (popup, flags, spawnPiece+spawn, quests+quests-chain, go-to-labels); internals/ (engine surface + evidence-tier table); deployment.md (per-machine locations note + deploy/verify usage + Player.log behaviors + validation behaviors); open-questions page (the vocabulary card's full gaps list, open-ended form). **RED:** content read vs SC-6 arms fails (docs absent). **GREEN:** author from the corpus-verified cards. **Tier marks:** no authored tests — content reads. **Instrument:** SC-6 content read vs the three comparators. **Guard:** claims carry evidence tiers (R-5) — provenance table is the guard instrument.
- **Item P7 (SC-7) — lessons-learned infra.** **Deliverable:** lessons-learned/README.md (lifecycle + promotion convention) + lessons-learned/session-2026-12-23/README.md + artifacts/ (seed lessons: round-trip confirmation; UI-advisory blind spot — card grounds; dispatch background-probe cleanup — session ground, stated as such). **RED:** structure check fails. **GREEN:** author. **Tier marks:** no authored tests — content read. **Instrument:** SC-7 content read. **Guard:** lessons do not duplicate docs reference truth (single-sourcing) — README states the boundary.
- **Item P8 (SC-8) — roadmap.** **Deliverable:** roadmap/README.md + roadmap/capability.yaml, books.yaml, ecosystem-watch.yaml — seeded statuses + links. **RED:** YAML parse fails (absent). **GREEN:** author. **Tier marks:** no authored tests — YAML parse. **Instrument:** SC-8 parse + content read. **Guard:** none at fresh-repo (no prior behavior) — guard states the links must resolve to existing artifacts/motes (self-check in item's instrument).
- **Item P9 (SC-1, SC-13, SC-14, SC-15 closures + SC-3 sweep; verification closure) — pre-PR gate.** **Deliverable:** executed instrument transcript over all 15 SCs (the PR body's evidence section), gitignore completeness re-check, squash rewrite of the branch to one reviewable commit, PR file (summary + evidence + closing `Closes #1`), HALT at the merge boundary. **RED:** full SC instrument run shows any failure → remediate before PR. **GREEN:** all instruments green; squash; PR filed. **Tier marks:** the SC instrument transcript is the PR-boundary evidence (pr-validation class, dispositioned at merge). **Instrument:** the full SC set as the spec's §4 table states. **Guard:** SC-13's repo-state field comparison and the no-mutation refusals (P4/P5 instruments as guards at their boundaries).

## 4. Dependency order

P1 (record+plan) → P2 (identity surfaces; P2 precedes everything content: attribution files are the tree's base) → P3 (seed book; precedes P4 because deploy's tracked-book derivation needs a tracked book to exist and SC-10's resolver must be executable against the tracked copy) → P4 (deploy; precedes P5 verify — deploy feedback is verify's consumer loop) → P5 → P6 (docs; needs no P4/P5 but precedes P7: the lessons' promotion convention names docs as destination) → P7 (lessons) → P8 (roadmap; links resolve to docs/lessons artifacts) → P9 (gate: all SCs, squash, PR). No cycles.

## 5. Deferrals

- Deploy tool's per-machine default log path: resolved at use time from environment (owner: spec R-3/R-4 design decisions; implemented in P5).
- Custom-level file landing location: docs open-question (owner: docs open-questions page, P6; vocabulary card gap).
- CI: out of scope per spec §2 (owner: future spec).
- Roadmap item scheduling/priorities beyond seed content: roadmap tracks own future intake (owner: developer-issued goals or agent-proposed per discussion; recorded as roadmap README's convention).
- Editor-side harvesting (two-way sync): excluded per spec §2 (owner: future spec if the editor becomes an authoring surface).

## 6. Traceability

| Item | SCs |
|------|-----|
| P1 | SC-9 (order residue), record state for SC-1's store entry |
| P2 | SC-2, SC-11, SC-12 (attribution prongs), SC-3 (gitignore support) |
| P3 | SC-10 |
| P4 | SC-4, SC-15 |
| P5 | SC-5 |
| P6 | SC-6 |
| P7 | SC-7 |
| P8 | SC-8 |
| P9 | SC-1 (full-inventory run), SC-3, SC-4, SC-12, SC-13, SC-14, SC-15 (closures) — the gate's full run |

## 7. Verification summary

Fact/content checks: P1, P2, P6, P7, P8 (instruments: git ls-files, content reads, YAML parse). Executed behavioral instruments at cycle time: SC-4 staging run (P4), SC-5 log run (P5), SC-10 resolver (P3), SC-3 sweep (P2/P9), SC-9 rev-list + submodule checks (provisioning, P1), SC-13 gh field read (P9). Authored tests: none — this plan authors no test files; every instrument is an executed check whose transcript lands in the PR body's evidence section (pr-validation class, dispositioned at merge). Unobserved failure modes and their routes: instance-side game behavior beyond load validation (Player.log surface) — caught by human playtesting at the PR-merge gate (the spec's verify helper reports only load state); docs semantic drift versus game patches — caught by the ecosystem-watch roadmap track and future session re-verification; store integrity beyond the validator — caught by the tool's own loud-report posture and future session-init sync.
