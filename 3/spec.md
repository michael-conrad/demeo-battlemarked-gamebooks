## 1. Intent and Executive Summary

**Problem Statement.** The `.opencode` submodule (deck distribution) was installed in this repository during #1's implementation; the developer states it was never discussed and is not in scope for the books corpus. A vendored instruction deck (its full tree, ~27,000 tracked items) sits inside a content-and-tooling repo whose consumers read books and docs, not agent infrastructure.

**Root Cause / Motivation.** The deck install was introduced as the mechanism to make the issue-store tool's workspace-root provisioning native during spec #1 authoring (the tool anchors by walking up to the nearest `.opencode/`). The mechanism entered the spec as an R-8 requirement without being part of the developer's stated intent — scope creep by design-decision, caught at implementation review (the developer's directive, 2026-12-23: "that addition was never discussed and is not in scope. fix it, file spec, file PR").

**Approach Chosen.** Remove the submodule and its `.gitmodules` entry; de-point the attribution surface (AGENTS.md — no floor pointer; the repository carries no agent instruction deck); keep the already-provisioned issue store (its `issues-data` branch and record artifacts are this repo's data and remain authoritative) with issue operations continuing through the platform CLI; leave everything else delivered by #2 untouched.

**Key Design Decisions.** The store survives removal — it is data in this repo, not a deck artifact; the tool that manages it goes away with the deck, so store mutations route through the platform CLI (`gh`), and any future deck re-install returns provisioning questions with itself. The store's records reference the deck records by qualified `owner/repo#N` names, which stay resolvable.

## 3. Requirements

- **R-1**: The repository tree SHALL NOT carry the `.opencode` submodule or a `.gitmodules` file (no gitlink, no entry).
- **R-2**: `AGENTS.md` SHALL state plainly that no agent instruction deck is carried, and SHALL NOT point at `floor.md`/`.opencode`; issue-store operations SHALL be noted as tracker-first (`gh`), with the store branch preserved.
- **R-3 (preservation)**: Everything else delivered by the setup PR (books/, docs/, lessons-learned/, roadmap/, tools/, README/NOTICE/LICENSE, the store itself and its record artifacts) remains unchanged by this fix.
- **R-4 (negation)**: The fix MUST NOT remove or rewrite store records beyond the operative-truth amendment of the superseded provisions in record 1, and MUST NOT introduce any replacement agent infrastructure.

## 4. Success criteria

| ID | Criterion | Class | Instrument |
|----|-----------|-------|------------|
| SC-1 | No `.opencode` gitlink and no `.gitmodules` in the tracked tree | structural | `git ls-files` presence-absence + `git submodule status` empty |
| SC-2 | AGENTS.md states the no-deck fact and carries no `floor.md`/`.opencode` pointer | structural | Content read |
| SC-3 | Seed book, tooling, docs, lessons, roadmap, README/NOTICE/LICENSE, README-facing layout unchanged; store artifacts present | structural | `git ls-files` diff against the pre-fix tree, limited to the two removals + AGENTS.md; `git -C .issues status` clean |
| SC-4 | Record 1's operative-truth amendment present (R-8/SC-9 submodule provision superseded, store-provisioning stays delivered) | structural | Content read of the store's spec artifact + the remote body reconciled |

## 6. Traceability

| Requirement | SCs |
|-------------|-----|
| R-1 | SC-1 |
| R-2 | SC-2 |
| R-3 | SC-3 |
| R-4 | SC-4 |

## 10. Completion gate

Every SC passes before this fix is complete; partial implementation is not permitted.
> Full spec and plan artifacts: https://github.com/michael-conrad/demeo-battlemarked-gamebooks/tree/issues-data/3/
