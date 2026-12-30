# [SPEC] Repo setup — books corpus mirror, docs (progressive disclosure), lessons-learned infra, roadmap, deploy/verify tooling, deck + store provisioning

## 1. Intent and Executive Summary

**Problem Statement.** The validated capability — agent-authored Demeo x D&D: Battlemarked campaign "game books" (plain-text `campaign.yaml` + `.enc`, verified end-to-end 2026-12-23) — has no home: book content lives as disposable folders inside the game's Proton-prefix Documents directory; the supporting research (four research cards in the consuming repo's issue store) sits in another repository; no repo, docs, lessons, or roadmap infrastructure exists anywhere for the map-development work.

**Root Cause / Motivation.** The capability is proven and shareable in principle (books are plain-text folders — the only distribution format in existence today, official publication being roadmap-only), but it is session-bound: nothing versioned, nothing documented, nothing remembered across sessions beyond research cards held elsewhere. A dedicated public repo makes the corpus durable, shareable, and agent-operable.

**Approach Chosen.** Public repo `demeo-battlemarked-gamebooks` (created 2026-12-23 on GitHub under michael-conrad), structured as: `books/<BookName>/` — one folder per complete game book, mirroring the game's live `Campaigns/` layout (each book folder mirrors its on-disk form as verified on the local instance and corpus: `campaign.yaml` + `encounters/` with its `pieces/` subfolder, per the DSL census card under Documentation Sources; plus the level/scene files a book's custom levels produce, whose landing location is one of the tracked open questions); `docs/` progressive-disclosure file-structure reference (agent-ingest-first, YAML-first); `lessons-learned/` per-session correction catalogs with a consumed lifecycle and an agent-judged promotion path into docs/tooling; `roadmap/` machine-readable three-track roadmap (capability / books / ecosystem-watch) with statuses and links; `tools/` deploy/verify loop tooling and linters; `.opencode` submodule (michael-conrad/.opencode) making sessions in this repo deck-governed and native issue-store provisioning possible; LICENSE (MIT) + NOTICE with both vendors' attribution; initial seed book import of the validated `Agent_Prototype_1`. Authoring authority is one-way: the agent authors in the repo and deploys copies of tracked books into the game instance for play/compile testing; the editor is a verification surface; the instance's non-repo books are never touched.

**Alternatives Considered & Why Discarded.**
- Git worktree mounted at the game's Campaigns root: rejected — colocates the source of truth with a Steam-managed prefix (nuke/verify risk) and buys by-construction sync the stated one-way flow does not need.
- Two-way sync with editor edits as first-class input: rejected — the developer stated the agent authors primarily in the repo and syncs to the game folder for play testing and compile testing; the editor stays a verification surface.
- Mark-free slug (`gamebook-forge` / `gamebook-codex`, both zero-collision): rejected by developer decision 2026-12-23 in favor of discoverability; the slug carries `demeo` (live mark, nominative/descriptive use) with the disclaimer package load-bearing, and `battlemarked-…` (no USPTO registration found — the weaker-mark alternative) is retained as the documented fallback for re-check at launch time.
- Content repo split from framework repo: premature; the `books/` top-level split inside one repo avoids the fork before any corpus exists.

**Key Design Decisions.**
- **One-way deploy, tracked-books-only mutation surface** — sync discipline is the property that makes the git corpus useful; one-way has no drift failure mode, and deploy reads git's own index to know what a book is. Refusals (non-book path, no campaign.yaml) keep the write surface honest.
- **Docs are agent-first and root-agnostic** — the primary consumer is AI agents: structured YAML-first data over prose; no absolute paths, usernames, or machine names ever committed; per-machine facts documented as resolved-at-use-time.
- **Lessons ≠ docs** — reference truths promote into docs; tooling insights promote into tooling; the promotion decision is agent judgment (intent-decidable, never scripted — no keyword criteria, no counts); lesson records remain dated evidence and carry consumed markers once promoted or retired.
- **Deck submodule before store provisioning** — the `local-issues` tool anchors its `PROJECT_DIR` by walking up to the nearest `.opencode/` directory (source: `.opencode/tools/local-issues`, constants at the file head); with the submodule installed, the walk-up resolves to this repo and workspace-root store provisioning is unconditional; provisioning pushes trunk `main` before `issues-data` per the deck's provisioning contract (.opencode#2792).
- **Trademark posture**: dual disclaimers verbatim (Wizards' fan-content-policy template plus a Resolution Games equivalence, mirroring the game's own Steam attribution line), no logos, no copied rule text, non-commercial; the research's re-check-before-launch items live on the ecosystem-watch roadmap track.

**User Intent / Original Prompt.** Developer directives driving this spec, verbatim and dated (2026-12-23 unless noted): "we need to setup a new repo this game map development. with initial specs for setting up the repo and for setting up the game map development lessons learned infrastructure as well as the use of roadmaps to guide development."; "the repo needs to use a subfolder structure per full scenario setup, fully multimap quests, and so forth, each subfolder representing one entire game book, the subfolder structure should be a mirror of what the actual game custom books folder uses so a) we can test and run the scenarios, b) so we can track via git in a dedicated repo for all books for shareable custom games. [the git and live game subfolders need to kept in sync for the git to be of any use]"; "the agent will primarily be creating/editing in the repo, then sync to the game folder for play testing, compile testing, and so forth."; "the promotion path shall be based on ai intelligent decision making"; "and additionally a dedicated set of docs for the actual game file structures and requirements."; "and is for ai agent consumption (primarily)"; "the repo can be public"; "docs need to be progressive disclosure in basis (non-strict); initial research into the full DSL would be good, even if it means decompiling things."; "let's use something more similar to demeo-dnd-custom-games; suggestions? discuss."; "use this slug" / "`demeo-battlemarked-gamebooks`" (dec 23, twice); "proceed to new repo setup, owner org: michael-conrad".

## 2. Not Included

- CI pipelines / hosted runners — the deploy/verify loop is a local, operator-driven tool; CI is a future item with its own spec (deck's ci-boundary discipline).
- VR/Quest-side content, game client patching, or anything touching the shipped game's binaries — observational analysis only.
- Two-way sync tooling — one-way deploy only for now; editor-side harvesting returns as a spec if the editor becomes a first-class authoring surface.
- The game instance's non-repo books (shipped sample, the developer's Fort_Bab_1 saves) — never tracked, never mutated by repo tooling.
- Paywalls, content gating, any commercial layer — excluded by the trademark posture.
- Copied rule text / licensed-assets redistribution (Wizards IP verbatim beyond short descriptive references; game art/logos) — excluded by the same posture.
- Third-party content hosting beyond first-party book folders (no DMCA-surface risk taken).

## 3. Requirements

- **R-1 (structure)**: The repo SHALL carry `books/<BookName>/` folders mirroring the game's `Campaigns/` layout — each a complete shareable book (campaign.yaml + encounters/ including its pieces/ subfolder, as the on-disk form verified 2026-12-23 records it, plus level/scene files where the book uses editor-built custom levels, landing location per the tracked open question); non-book infrastructure (docs/, lessons-learned/, roadmap/, tools/, .opencode, AGENTS.md, LICENSE, NOTICE, .gitignore, README.md) lives at the repo root; book folders contain book content only.
- **R-2 (attribution)**: `README.md` SHALL carry, verbatim: the Wizards fan-content-policy disclaimer template ("…is unofficial Fan Content permitted under the Fan Content Policy. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. (c)Wizards of the Coast LLC."), an equivalent Resolution Games line ("Not affiliated with or endorsed by Resolution Games AB. Demeo is a trademark of Resolution Games AB."), and the unofficial framing; it SHALL link the official editor announcement as the source tool. README MUST NOT include logos copied from either vendor, copied rule text, or content implying official status.
- **R-3 (root-agnostic)**: Committed content SHALL NOT embed absolute user paths, machine names, usernames, or credentials; the game's Proton-prefix Documents path SHALL be documented as a per-machine fact resolved at use time.
- **R-4 (deploy tooling)**: `tools/` SHALL include a deploy utility with two modes — copying the operator-named tracked books and copying all tracked books — into the live Campaigns directory; it SHALL refuse paths outside tracked book folders and folders lacking campaign.yaml, SHALL report the copied set, and SHALL NOT mutate the instance's untracked folders; a companion verify helper SHALL surface the game's post-reload campaign-load result from the game's Player.log — the UserCampaignLoader result lines recorded in the feasibility card (the "not loading '<path>':" per-node detail and the "N loaded, M failed" summary), plus the [UserCampaigns]-tagged per-book loaded lines observed on the live instance (Documentation Sources, live-game-instance row) — as deploy feedback.
- **R-5 (docs seed)**: `docs/` SHALL carry the DSL/file-structure reference seeded from the verified research, structured in progressive-disclosure layers — quick reference (schema + statement/trigger/condition tables), per-construct detail (semantics, validated examples, failure notes), engine-internals notes — with every claim carrying its evidence tier (corpus / metadata-strings / online), the observed Player.log validation behaviors included where load-bearing, and the open questions tracked explicitly, seeded at writing time with the vocabulary card's full gaps list (onCustom trigger args; hero-piece customClass/loot in user campaigns; custom-level file landing; gameOver trigger reachability; overrideStats/overrideCards true-semantics; EncounterTriggerId member list versus TriggerTypes naming deltas; AiBehaviourDetails parameter exposure) and growing as evidence lands.
- **R-6 (lessons infra)**: `lessons-learned/` SHALL carry the per-session catalog structure (session-YYYY-MM-DD/README.md + artifacts/) plus a governing README: when lessons are written (authoring/verification sessions), when they are read (session start), their lifecycle (open → promoted → consumed/retired with markers), and the promotion convention — destinations are docs and tooling, decided by agent judgment, never scripted.
- **R-7 (roadmap)**: `roadmap/` SHALL carry the three-track YAML roadmap — capability (tooling/docs coverage milestones), books (corpus projects), ecosystem-watch (game patches, publication feature, metadata-tooling gap, mark re-checks) — each item with status and links to the lessons/specs that motivated it; a human-readable summary view is permitted.
- **R-8 (deck + store)**: The repo SHALL carry the `.opencode` submodule at michael-conrad/.opencode and a pointer-only AGENTS.md; the issue store SHALL be provisioned via local-issues with trunk main's root commit not postdating issues-data's root commit on origin; issue tracking thereafter per the installed deck's discipline.
- **R-9 (seed book + license)**: The validated prototype SHALL be imported as `books/Agent_Prototype_1/` (content-identical to the validated folder; metadata churn fields reset to repo-side values); the repo SHALL carry LICENSE (MIT) and NOTICE carrying both vendors' attribution lines.
- **R-10 (negation, setup)**: The setup MUST NOT: use the vendors' marks in any logo-like fashion or imply official status; install paywalls or content gating; commit the game instance's metadata churn (schemaVersion migrations, revision/signature rewrites) as tracked authority — a deployed book's in-game mutations are overwrites on the next deploy; run any deploy against a folder lacking campaign.yaml.
- **R-11 (preservation)**: The repo's created identity SHALL be preserved — public visibility and the creation description; branch topology is owned by R-8's provisioning, not preserved (the created state's absence of branches is superseded by provisioning); the live instance's non-repo books and the sample campaign are outside this repo's write surface and SHALL remain untouched.

## 4. Success criteria

| ID | Criterion | Class | Instrument |
|----|-----------|-------|------------|
| SC-1 | Repo tree carries the specified layout (books/Agent_Prototype_1 present; docs/, lessons-learned/, roadmap/, tools/, .opencode, AGENTS.md, LICENSE, NOTICE, README.md, .gitignore at root) | structural | `git ls-files` on the implementing branch checked against the R-1 inventory |
| SC-2 | README carries the verbatim Wizards template, the RG equivalence, the unofficial framing, and the official-editor pointer, and contains no copied rule text, no vendor logos, and no official-status implication | structural | Content read of README.md against R-2's full prong set |
| SC-3 | No tracked file embeds absolute user paths, usernames, machine names, or credentials | structural | Sweep of `git ls-files` content for the session's known machine values (username, /home/…) plus a credential-pattern sweep (private-key headers, provider token forms like ghp_/github_pat_, password/secret/token assignments) — absence check |
| SC-4 | Deploy utility: named-book mode and all-tracked-books mode both copy exactly the tracked folders into the target, refuse non-book and campaign.yaml-less paths, name the copied set, and never delete pre-existing staged content | behavioral | Executed run against a staging directory (never the live instance) exercising both modes + both refusal classes; staging pre/popost state compared |
| SC-5 | Verify helper reads the game's Player.log and reports the latest UserCampaignLoader load result, naming all three observed line surfaces: the [UserCampaigns]-tagged per-book "loaded '<guid>' from '<path>'" lines, any "not loading '<path>':" per-node detail lines, and the "N loaded, M failed" summary line | behavioral | Executed run against the real Player.log, output compared to the direct read of the same file |
| SC-6 | docs/ seeds the layered reference: quick-ref tables enumerate ≥ the corpus-verified trigger/statement/condition sets, per-construct section exists for ≥ popup/flags/spawnPiece/quests, engine-internals layer present, every enumerated claim carries an evidence-tier tag, open questions listed, the per-machine locations note present (game-instance Documents path documented as resolved at use time), and the observed Player.log validation behaviors covered where load-bearing | structural | Content read of docs/ against the full-vocabulary card plus the feasibility card (Player.log behavior strings) and the live-instance source row (tag + line forms) |
| SC-7 | lessons-learned/ carries the catalog structure, the governing README (lifecycle + agent-judged promotion convention with docs and tooling destinations), and ≥2 seeded lessons whose dated grounds cite the feasibility/vocabulary cards (round-trip confirmation; UI-advisory blind spot) | structural | Content read against R-6 and the named cards |
| SC-8 | roadmap/ carries the three tracks as parseable YAML with seeded items+statuses; ecosystem-watch includes schema-migration watch, publication-feature watch, metadata v39 tooling gap, mark re-check-before-launch | structural | YAML parse + content read against R-7 |
| SC-9 | .opencode submodule resolves to michael-conrad/.opencode; AGENTS.md is pointer-only; `main`'s root commit does not postdate `issues-data`'s root commit on origin | structural | `git submodule status` + `git -C .opencode remote get-url origin`; content read of AGENTS.md; after fetching both branches: `git rev-list --max-parents=0 origin/main` and `git rev-list --max-parents=0 origin/issues-data`, then compare the two root commits' author dates (main ≤ issues-data) |
| SC-10 | books/Agent_Prototype_1 content resolves internally: every flag/piece/quest reference defined; content matches the validated prototype (modulo the R-9 metadata-churn reset) | structural | The reference-resolver check executed on the tracked copy + content diff against the staged folder |
| SC-11 | LICENSE (MIT) present; NOTICE carries both attribution lines as R-2 states them | structural | Content read |
| SC-12 | No tracked content implies official status (no mark-styled logos, no vendor assets beyond the disclaimers' text references) | structural | Content read of README/NOTICE/docs headers for mark-adjacent artwork or endorsement phrasing — absence check |
| SC-13 | Repo state preserved: repository is public and its description equals "Unofficial custom-campaign game books and file-format documentation for Demeo x Dungeons & Dragons: Battlemarked. Not affiliated with or endorsed by Resolution Games AB or Wizards of the Coast." (the creation-time values of 2026-12-23) | structural | `gh repo view --json isPrivate,description` and field comparison against the values recorded in this section |
| SC-14 | No paywall/gating mechanism exists in tracked tooling or docs (no payment code paths, no access-control gates on content) | structural | Sweep of tools/docs for payment/gating keywords — context-judged absence check (structural because the repo's own tooling surface is what is checked) |
| SC-15 | The deploy utility's write surface is bounded to tracked book folders by construction — its copy set derives solely from tracked book folders named in git's index, and every path outside that set is refused | structural | Source read of the deploy utility confirming the copy set's derivation (git index → named book folders → copied paths only) and the refusal path for out-of-set targets |

## 5. Dependencies

| Reference | Relationship | Status |
|-----------|--------------|--------|
| Research cards: trademark verdict, full DSL vocabulary, feasibility+round-trip (consuming repo's store, .issues/research-cards/, dated 2026-12-22/23) | Seed content for docs (R-5) and lessons (R-6); rules R-2 embeds | satisfied |
| DSL census/inventory card (companion of the 2026-12-22 feasibility card, per both cards' headers; same store) | Grounds the on-disk book-folder layout R-1 mirrors (campaign.yaml + encounters/ + encounters/pieces/) | satisfied |
| Deck records .opencode#2746 / #2873 (delivered) — playwright browser-first + routing-transfer | Govern future research/tool dispatches from this repo (loadable via the installed deck) | satisfied |
| Deck provisioning contract .opencode#2792 | Governs provisioning order SC-9 verifies | satisfied |
| Validated prototype + round-trip experiment (game instance folders) | Seed content for R-9 (SC-10's content comparator is the staged prototype folder); the Player.log surface SC-5 reads is owned by the live-instance source row | satisfied |
| Live game instance (this machine) | Provides the deploy-target state SC-4 stages against and the Player.log surface SC-5 reads; also grounds the instance-content claims (sample, developer-saved Fort_Bab_1, the two experiment/prototype books) | satisfied |

## 6. Traceability

| Requirement | Success criteria |
|-------------|------------------|
| R-1 | SC-1, SC-10 |
| R-2 | SC-2, SC-12, SC-11 |
| R-3 | SC-3, SC-6 (per-machine-locations arm) |
| R-4 | SC-4, SC-5 (all three result surfaces), SC-14 (tooling surface), SC-15 (tracked-only copy derivation) |
| R-10 | SC-12 (marks/official-status prong), SC-14 (paywall/gating prong), SC-4 (missing-campaign.yaml refusal prong), SC-10 (churn-reset prong, alongside R-9) |
| R-11 | SC-13 (created identity), SC-15 + SC-4's refusal/no-delete arms (instance write-surface exclusion — the untouched-unchanged property bounded by construction) |
| R-5 | SC-6 |
| R-6 | SC-7 |
| R-7 | SC-8 |
| R-8 | SC-9 |
| R-9 | SC-10, SC-11 |

## 7. Documentation Sources

| Source | Type | Location | Verification |
|--------|------|----------|--------------|
| Trademark landscape card | research | opencode-config store .issues/research-cards/2026-12-23-trademark-fan-repo-naming-verdict.yaml | Read; primaries fetched in-session 2026-12-23 (TSDR, fan policy, RG ToU/EULA, DMCA archive) |
| Full DSL vocabulary card | research | opencode-config store .issues/research-cards/2026-12-23-battlemarked-dsl-full-vocabulary.yaml | Read; tier-2 evidence (metadata v39 targeted parse, catalog.bin scan, four-campaign corpus re-read) 2026-12-23 |
| Feasibility + round-trip card | research | opencode-config store .issues/research-cards/2026-12-22-demeo-dd-battlemarked-agent-editor-feasibility.yaml | Read; live-verified locally incl. the Player.log load-summary observation recorded in its next_step, 2026-12-23 |
| local-issues tooling source (PROJECT_DIR walk-up anchor; workspace-root as unconditional store host) | code | opencode-config repo .opencode/tools/local-issues (PROJECT_DIR constant block; _is_store_host) | Read 2026-12-23 (provisioning ORDER is grounded by .opencode#2792, not by this file) |
| Deck provisioning contract (trunk before store-branch push order) | deck record | .opencode#2792 — record at opencode-config store .opencode/.issues/2792/spec.md | Read 2026-12-23 |
| Battlemarked DSL inventory + corpus census card | research | opencode-config store .issues/research-cards/2026-12-23-demeo-battlemarked-encounter-dsl-inventory.md | Read 2026-12-23; grounds the book-folder on-disk layout (campaign.yaml + encounters/ + encounters/pieces/) |
| Live game instance (this machine) | observational | Player.log + Campaigns directory of the running Steam installation | Direct read 2026-12-23: UserCampaignLoader lines carry the bracket tag [UserCampaigns] and the forms "loaded '<guid>' from '<path>'" / "not loading '<path>':" / "N loaded, M failed"; the Campaigns directory contains the shipped sample, developer-saved Fort_Bab_1, RT_Test_1, Agent_Prototype_1 |

## 8. Cost Frame

- SC-4/SC-5 (behavioral): acting costs one staging deploy run + one log read; skipping costs an unverified copy machine — the silently-wrong-sync class the developer's directive warned against.
- SC-9: acting costs one submodule read, one remote read, and two commit-list API calls; skipping costs store-first provisioning (forge default or wedged store branch — the defect classes the provisioning contract .opencode#2792 exists to prevent).
- Content SCs: acting costs bounded reads; skipping costs silent rot of docs/lessons relative to verified truth.
- SC-13: acting costs two field comparisons; skipping costs silent repo-identity drift.

## 9. Edge Cases

- **Condition**: deploy invoked for a folder without campaign.yaml, or a path outside tracked books. **Expected behavior**: refusal, non-zero exit, no copy, named reason. **Resolution**: R-10/SC-4.
- **Condition**: the game migrates a deployed book's schema on load (19→24 observed). **Expected behavior**: instance-side churn only; next deploy overwrites; verify helper reports the load result. **Resolution**: R-10's churn prong + R-4.
- **Condition**: Resolution ships the official publication feature. **Expected behavior**: ecosystem-watch item flags it; share/deploy strategy revisited via a new spec item. **Resolution**: R-7 seed.
- **Condition**: a session works this repo without prior context. **Expected behavior**: AGENTS.md pointer + installed deck bootstrap deck governance and the local store; lessons catalog read at session start. **Resolution**: R-6/R-8.
- **Condition**: an operator names a tracked book that was renamed in-repo but still exists under the old name on the instance. **Expected behavior**: deploy creates the new folder and leaves the old one untouched (tracked-books-only surface) — stale instance folders are an operator cleanup, never automatic deletion. **Resolution**: named as the tool's stated behavior in docs (R-4's report names the copied set).

## 11. Operative-truth amendment (2026-12-23, by record 3)

Spec #3 supersedes the submodule install: R-8's ".opencode submodule" provision and SC-9's submodule-resolver arm are superseded (the agent instruction deck is removed from this repository by design; issue-store provisioning stays as delivered — trunk main before issues-data — and store operations route through the platform CLI). AGENTS.md remains, de-pointed per record 3. Traceability rows for the affected SCs updated below.

| Requirement | SCs |
|-------------|-----|
| R-8 (as amended) | store: `issues-data` provisioned and root-date ordering verified (delivered); submodule arms removed |


## 10. Completion gate

Every success criterion passes before this deliverable is complete; partial implementation is not permitted.

## 12. Operative-truth amendment (2026-12-30, by record 7)

Spec #7 supersedes the one-way deploy posture (R-4/R-10 one-way arms; §2 "Two-way sync tooling … returns as a spec if the editor becomes a first-class authoring surface"): the editor has become the developer's authoring surface, so two-way sync is now a standing rule (repo ↔ live Campaigns folder; AGENTS.md; docs/deployment.md absorb→repair→validate→deploy-back). Deploy remains repo-authoritative and never deletes; instance-side editor saves are absorbed wholesale and repaired (E14 digit rows) before redeploy.
