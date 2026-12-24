# opdc/ — One Page Dungeon Compendiums (2010–2020)

Reference library: the **One Page Dungeon Contest** (OPDC) compendiums, the community
one-page-dungeon collections used as source inspiration for books in this repository.

- Official contest site: <https://www.dungeoncontest.com/> (contest still runs annually)
- Compendiums compiled & laid out by **Aaron Frost**; organizers: Alex Schroeder
  (2010–2013), Random Wizard (2014–2016), Aaron Frost (2017–2020)
- **License:** every entry is released under **Creative Commons
  Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)** — stated on each compendium's
  cover page, in each foreword ("every entry is licensed under the Creative Common
  Attribution-Share Alike 3.0 license for all to use"), and (spot-verified across
  ~1,300 pages by OCR sweep) on the individual entry pages themselves
  (creativecommons.org/licenses/by-sa/3.0 links or CC/BY/SA badge marks).
  Cover art: Michael Richards, CC BY 3.0 (attribution on each cover).
- Contest rules (both then and now) require entries to be original work free of
  other parties' IP (<https://www.dungeoncontest.com/submission-rules>).
- D&D/Battlemarked trademarks are not involved; this content is independent of
  Wizards of the Coast and Resolution Games.

## Files

All PDFs below are **recompressed copies** (see "Recompression" below) of the
original public downloads. Page numbering inside PDFs/entries is unchanged.

| Slug | Original compendium | Year | Pages | Size |
|---|---|---|---|---|
| `opdc-2010-compendium.pdf` | opdc_300ppi_2010.pdf | 2010 | 71 | 56 MB |
| `opdc-2011-compendium-v6.pdf` | opdc_300dpi_2011_v6.pdf | 2011 | 70 | 54 MB |
| `opdc-2012-compendium.pdf` | opdc_300ppi_2012.pdf | 2012 | 113 | 84 MB |
| `opdc-2013-compendium-v2.pdf` | opdc_pdf_2013_v2.pdf | 2013 | 78 | 21 MB |
| `opdc-2014-compendium-v2.pdf` | opdc2014_pdf_v2.pdf | 2014 | 116 | 32 MB |
| `opdc-2015-compendium.pdf` | opdc_300ppi_2015.pdf | 2015 | 106 | 80 MB |
| `opdc-2016-compendium-v14.pdf` | opdc2016_v14.pdf | 2016 | 69 | 18 MB |
| `opdc-2017-compendium.pdf` | opdc_300ppi_2017.pdf | 2017 | 87 | 68 MB |
| `opdc-2018-compendium-part1of2-pages001-087.pdf` | opdc_2018_final_large.pdf | 2018 | 87 (of 174) | 59 MB |
| `opdc-2018-compendium-part2of2-pages088-174.pdf` | opdc_2018_final_large.pdf | 2018 | 87 (of 174) | 72 MB |
| `opdc-2019-compendium.pdf` | opdc_2019_large.pdf | 2019 | 134 | 97 MB |
| `opdc-2020-compendium-part1of2-pages001-083.pdf` | OPDC_2020_borderless_larger.pdf | 2020 | 83 (of 166) | 59 MB |
| `opdc-2020-compendium-part2of2-pages084-166.pdf` | OPDC_2020_borderless_larger.pdf | 2020 | 83 (of 166) | 70 MB |

Slug format: `opdc-<year>-compendium[-<revision>].pdf`; large compendiums are split
into `part<n>of<m>-pages<first>-<last>` slices.

## About the splits

2018 and 2020 exceed GitHub's 100 MiB per-file limit as single PDFs, so each is
split into two parts **at a page boundary** (one dungeon never spans two pages —
entries are one-page dungeons). Parts are named with the physical PDF page range
they contain; concatenated they reproduce the full compendium in order. Nothing
was cut, reordered, or removed. Revision suffixes (`v2`, `v6`, `v14`) preserve the
original download's version tag — they refer to the compendium's own draft
numbering, not anything in this repository.

## Recompression

Recompressed with a lossless-structure pipeline (PyMuPDF): each embedded page
image is re-encoded JPEG at ~quality 66 (chroma 4:2:0), resolution kept at the
original 300 ppi (letter), grayscale kept grayscale; text layers, page geometry,
per-page CC license marks and metadata preserved; identical duplicate objects
deduplicated. Originals are kept out of git under `opdc/orig/` (gitignored) and
remain obtainable from the official site links above if ever needed.
Verification: page counts, page sizes and text-layer line counts identical to the
originals; per-page render smoke tests pass.

## Use in this repo

Entries are system-neutral, one-page dungeons usable as design references or
adaptation sources for Battlemarked books. **If you adapt an entry** (art, map,
room text, monsters, etc.), the resulting book must carry a CC BY-SA
attribution line crediting the entry's author(s) and pointing at the license
(share-alike applies to adaptations). Per-entry authors are listed in the page
itself, the compendium table of contents, and the award pages. See `NOTICE.md`
for the repository-wide attribution policy.
