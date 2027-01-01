# 2027-01-01 — Ruine_Drachenstein_German reference update absorbed

## What arrived

`books/Ruine_Drachenstein_German.zip` downloaded today (untracked, stray-zip
convention) — the community author's updated version of the castle book:
`piece_3` reworked + `scenario_4` re-splits for all three level encounters
(`level_1/2/3.enc`, new), `Dragon_Castle.lvl` rebuilt (162 KB), metadata
refresh. Four levels / names unchanged otherwise.

## Absorb flow (downloaded zip ≠ instance save)

The two-way-sync rule covers instance↔repo, but a downloaded reference
update flows **downloaded zip → repo → deploy**: absorb wholesale over
`books/Ruine_Drachenstein_German/` (keep the repo-owned `README.md`,
never merge the corpus by hand), keep byte-fidelity (0 repair attempts),
`validate_book`, `deploy_books.py`, `diff -r` repo↔instance.

## Validate counts (byte-fidelity debt mirror)

116 errors / 13 notes, down from 121/21 at the 2026-12-29 spec — cleaner,
but the same families: no-name events, else blocks, unproven `tile`
statements, required-metadata gaps. Not repair targets.

## Line-ending nuance

The new zip's `.enc` files ship **LF**, while the `.gitattributes` contract
declares `eol=crlf` (index LF, worktree CRLF). Git warns "LF will be
replaced by CRLF" on these — next checkout will rewrite them CRLF. The
deploy happened on the LF bytes (instance currently byte-identical to the
pre-touch worktree), but a later checkout + re-deploy will hand the
instance CRLF. Harmless to the loader; the canonical contract stays
worktree-CRLF, not zip-exact bytes.
