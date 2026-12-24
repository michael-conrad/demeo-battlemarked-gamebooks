# opdc/ AGENTS.md

Directory deck for the OPDC compendium reference library. `opdc/README.md` is the
canonical manifest; `NOTICE.md` carries the repository-wide attribution. The repo
root `AGENTS.md` pointer still governs (issue tracking tracker-first; no root deck).

## Hard rules

1. **Track or orig — nothing in between.** Every PDF sitting directly in `opdc/`
   must be git-tracked. Any PDF that is not part of the tracked library (original
   downloads, superseded re-exports, QA/temp renders) belongs in `opdc/orig/` and
   must stay untracked (gitignored). A stray untracked PDF at `opdc/` top level is
   a defect: move it to `opdc/orig/` or delete it before any commit.
2. **Committed copies are the documented recompressed forms.** Never commit raw
   original downloads (every one exceeds the GitHub 100 MiB single-file limit
   as-is; 2018/2020 additionally require the split). `opdc/orig/` stays
   byte-identical to the public downloads — no edits, no deletions, original
   filenames preserved.
3. **License hygiene.** Entries are CC BY-SA 3.0 (see `opdc/README.md` and
   `NOTICE.md`): never strip or crop in-file attribution/license marks. Any
   adaptation of an entry into `books/` carries per-book attribution to the
   entry author(s) with compatible ShareAlike terms. `opdc/orig/` files are for
   local inspection only.

## Procedures

- **Adding a compendium year / re-export:** copy the download into `opdc/orig/`
  under its original filename; recompress per `README.md` ("Recompression":
  PyMuPDF in-place DCT re-encode, quality ≈66, chroma 4:2:0, resolution retained,
  duplicate objects deduplicated, never growing an image); verify structural
  identity against the original (page count, page size, text-layer line counts,
  render smoke tests); commit with a `README.md` manifest row and the provenance
  slug `opdc-<year>-compendium[-<revision>].pdf`.
- **Splits** happen only at page boundaries (entries never span pages); slugs
  carry `part<n>of<m>-pages<first>-<last>`; concatenated parts must reproduce the
  full compendium in order.
- **Consistency:** keep `README.md` (manifest), `NOTICE.md`, and this deck aligned
  with each other whenever scope changes; PR-based workflow per repo convention.
- **Cleanliness:** `git status` in this directory must show nothing except the
  ignored `opdc/orig/` before any commit/push.
