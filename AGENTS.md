# AGENTS.md

No agent instruction deck is carried in this repository. Issue tracking is tracker-first (GitHub issues; the store's `issues-data` branch holds record artifacts, preserved). Project-local agent data: `lessons-learned/`.

## books/ ↔ live Campaigns folder — two-way sync (standing rule)

The repo's `books/` and the live game's custom campaign folders (`docs/deployment.md`
for per-machine paths) hold the same campaigns. **Neither copy is disposable** — keep
them in sync in every session that touches either, so nothing gets lost:

- **Repo → instance**: `python3 tools/deploy_books.py <book>` is repo-authoritative and
  one-way; it overwrites instance content and never deletes it (`--prune` only when a
  book file was actually removed from the repo).
- **Instance → repo**: the in-game editor is the user's authoring surface. After any
  editor save, absorb the instance save wholesale into `books/` — the editor
  re-serializes files (CRLF, revision/guid refresh, `.enc` re-splits, digit-only grid
  rows YAML-parsed as truncated ints, new levels added by the user). Absorb first,
  repair, re-apply repo edits on the absorbed base, run
  `python3 tools/validate_book.py`, deploy back.
- **Verify**: `python3 tools/verify_campaigns.py` reads the game's own load results
  from Player.log; 0 validator errors should mirror an empty editor Problems panel.
- **Never hand-type a book name or path** — glob it (`ls -d books/Galath_Gall*/`).
  A typed path with one wrong letter reads as "the book was deleted"; globs can't.
