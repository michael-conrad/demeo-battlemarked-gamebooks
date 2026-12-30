# Deployment + per-machine locations

Per-machine facts (never committed anywhere in this repo): the game's campaign folder and Player.log resolve at use time.

- Campaigns folder (Steam): the Proton prefix's `drive_c/users/steamuser/Documents/Battlemarked/Campaigns/`
- Player.log: `AppData/LocalLow/Resolution Games/Battlemarked/Player.log` in the same prefix (env var `BATTLEMARKED_PLAYER_LOG` accepted by tools)
- **Symlink bridge** (optional): any convenient location (e.g. `~/Documents/Battlemarked`) can be symlinked to the prefix's `drive_c/users/steamuser/Documents/Battlemarked` folder — pure view, no copy, transparent to the game and to deploy/verify tooling. The game only scans the `Campaigns` subfolder; sibling folders (e.g. player-added `Battlemaps/`) are ignored by the loader. A dangling link never affects the game (it always reads the real prefix path); if the Steam library/compatdata ever moves, re-point the link.

Deploy: `python3 tools/deploy_books.py [books...] --target <dir>` or `--home <home>` to derive the default. Copies tracked books only; refusals: untracked names, campaign.yaml-less folders; never deletes instance content.

Verify: `python3 tools/verify_campaigns.py` — reports the latest UserCampaignLoader load result: [UserCampaigns]-tagged per-book "loaded '<guid>' from '<path>'" lines, "not loading '<path>':" blocks (per-node reference detail), and the "N loaded, M failed" summary. Observed validation behaviors: missing flag/piece references abort load with exact per-node references; schema is migrated by the game on load (19→24 observed); the editor's UI warnings (quests not started, piece placement collisions) do not appear in the log — check the editor UI before relying on load-green.

## Two-way sync (standing rule, spec #7)

The repo's `books/` and the live Campaigns folder hold the same campaigns; neither
copy is disposable (AGENTS.md). Both directions are explicit procedures:

**Repo → instance (deploy).** `python3 tools/deploy_books.py <book>` is
repo-authoritative: it overwrites the instance's copy of tracked books and never
deletes anything (`--prune` only when a book file was actually removed from the
repo). After deploy, reload the game and run `verify_campaigns.py`.

**Instance → repo (absorb).** The in-game editor is the user's authoring surface:
editor saves change the instance (new levels, wired scenes, flipped step settings,
ground painting). After any editor save:

1. **Absorb wholesale** — copy the instance book folder over `books/<Book>/`. Never
   merge by hand: the editor re-serializes files, and an absorbed save is the true
   latest state (new files included — user-built levels, renamed `.enc` files).
2. **Repair the editor's re-serializations** — known hazards, all loader-visible:
   - CRLF line endings (the `.gitattributes` contract keeps the index LF);
   - metadata churn: `revision`, `guid`, `lastEditedBy(+Signature)` refresh — absorb
     as-is, don't fight it;
   - `.enc` re-split per step (`encounters/scenario_N.<StepId>.enc`) and per piece
     (`encounters/pieces/<piece>.enc`);
   - **digit-only grid rows** (floors/walls/wallKits/terrain) are written unquoted
     by the editor and YAML-parse as ints on the next read — leading zeros get
     eaten, truncating rows irrecoverably (`validate_book` E14 flags both the
     lossless and the truncated cases; re-deploy from the repo for truncated rows).
3. **Re-apply repo-side edits** on the absorbed base (any in-flight repo changes
   that the editor session did not carry).
4. **Validate + deploy back** — `python3 tools/validate_book.py <book>` (0 errors
   should mirror an empty editor Problems panel), then deploy the repaired copy.

Never hand-type a book name or path — glob it (`ls -d books/Galath_Gall*/`); a
typed path with one wrong letter reads as "the book was deleted".
