"""validate_book — whole-book validation over campaign.yaml + encounters/*.enc + levels/*.lvl.

Checks everything the loader checks at load (references, schema shape, sizes) plus the
failure modes the loader does NOT report (editor ad-visories and play-path wedges):
off-board spawn coordinates per level, unwired custom/ references, piece collisions.

Usage: python3 tools/validate_book.py [BOOK_DIR ...]   (default: every books/* folder)
Exit: 0 clean (warnings allowed), 1 any error.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bookmodel import engine_vocab as V                                    # noqa: E402
from bookmodel.campaign import Campaign, Problem, parse_campaign         # noqa: E402
from bookmodel.campaign import _Problems                                   # noqa: E402
from bookmodel.enc import Encounter, parse_encounter_file                  # noqa: E402
from bookmodel.enc import validate_encounters                              # noqa: E402
from bookmodel.lvl import Lvl, parse_lvl                                   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def validate_book(book: Path) -> tuple[list, list]:
    probs = _Problems()
    yf = book / "campaign.yaml"
    if not yf.is_file():
        return [Problem("error", str(book), "campaign.yaml missing")], []
    d = yaml.safe_load(yf.read_text())
    camp = parse_campaign(d, "campaign.yaml", probs)

    # scenes inventory: each entry must point at a real .lvl with matching sizes
    lvl_by_name: dict[str, Lvl] = {}
    lvl_paths_by_name: dict[str, Path] = {}
    for sc in camp.scenes:
        sp = f"campaign.yaml: [scenes[{sc.file}]]"
        fp = book / sc.file
        if not fp.is_file():
            probs.error(sp, f"declared levels file '{sc.file}' missing on disk")
            continue
        ld = yaml.safe_load(fp.read_text())
        lvl = parse_lvl(ld, f"{sc.file}", probs)
        if not (sc.sizeX == lvl.sizeX and sc.sizeY == lvl.sizeY):
            probs.error(sp, "scenes declared size does not match the file's sizeX/sizeY")
        if lvl.name:
            if lvl.name in lvl_by_name:
                probs.error(sp, f"duplicate scene name {lvl.name!r}")
            lvl_by_name[lvl.name] = lvl
            lvl_paths_by_name[lvl.name] = fp
        camp.scene_names.add(lvl.name)

    # encounters files: parse once, map path -> encounter names
    encs_by_file: dict[str, list[Encounter]] = {}
    for enc_rel in sorted((book / "encounters").rglob("*.enc")):
        rel = enc_rel.relative_to(book).as_posix()
        encs = parse_encounter_file(enc_rel.read_text(), rel, probs)
        validate_encounters(encs, rel, probs)
        encs_by_file[rel] = encs
        for pc in camp.pieces:
            if pc.interactionFile == rel:
                pass

    # piece interactionFiles must exist
    for pc in camp.pieces:
        if pc.interactionFile and pc.interactionFile not in encs_by_file:
            probs.error(f"campaign.yaml: [pieces[{pc.id}]]",
                        f"interactionFile '{pc.interactionFile}' missing")

    # per-step wiring + cross-refs (loader behavior + advisory risks)
    for sc in camp.scenarios:
        for st in sc.steps:
            stp = f"campaign.yaml: [scenario {sc.id} › {st.id}]"
            if st.type == "shop":
                continue  # shop UI step: no level/spawn/encounters obligations
            # level wiring
            if st.level.startswith("custom/"):
                name = st.level[len("custom/"):]
                if name not in camp.scene_names:
                    probs.error(stp, f"There is no Level called '{name}'. Choose another one.")
                board = lvl_by_name.get(name)
                bw = (board.sizeX, board.sizeY) if board else (0, 0)
            elif st.level.startswith("LevelDefinition_"):
                board = None
                window = V.ENGINE_LEVEL_EXTENTS.get(st.level)
                if window is None:
                    probs.note(stp, f"{st.level} has no observed extent window; spawn bounds unchecked")
            else:
                probs.error(stp, f"level reference '{st.level}' is neither LevelDefinition_* "
                                 f"nor custom/<scene>")
            # spawns in-bounds
            boardw = board.sizeX if st.level.startswith("custom/") and board else None
            boardh = board.sizeY if st.level.startswith("custom/") and board else None
            window = V.ENGINE_LEVEL_EXTENTS.get(st.level) if st.level.startswith("LevelDefinition_") else None

            def _check(x: int, y: int, what: str) -> None:
                if boardw is not None and not (0 <= x < boardw and 0 <= y < boardh):
                    probs.error(stp, f"{what} at ({x}, {y}) is off the "
                                     f"{boardw}x{boardh} scene — wedges the play path")
                elif window and not (window[0] <= x <= window[1] and window[2] <= y <= window[3]):
                    probs.warn(stp, f"{what} at ({x}, {y}) is outside the observed playable "
                                    f"window {window} for {st.level}")

            if len(st.heroSpawns) != 4:
                probs.error(stp, f"{len(st.heroSpawns)} heroSpawns (corpus always carries 4)")
            for i, hs in enumerate(st.heroSpawns):
                _check(hs[0], hs[1], f"heroSpawn[{i}]")

            # E8 [probe Problems panel]: a level step must be leaveable — a
            # 2x2Exit in spawn, or an event with goToNextStep/goToWorldMap.
            if st.type == "level" and (st.level or "").startswith("custom/"):
                has_exit = any(e.piece == "2x2Exit" for e in st.enemies)
                enc_rel = getattr(st, "encountersFile", None)
                flow = encs_by_file.get(enc_rel, []) if enc_rel else []
                has_transition = any(
                    n.name in ("goToNextStep", "goToWorldMap", "goToEncounter")
                    for e in flow for n in (e.body or []))
                if not has_exit and not has_transition:
                    probs.error(stp, "Heroes can't leave this Encounter — add a "
                                    "2x2Exit spawn or a goToNextStep/goToWorldMap event")

            # E9 [WalkProbe editor warnings]: spawn tiles are wall-checked in
            # both frames. Game frame y' = (sizeY-1) − spawn_y (fountain-bug
            # proof); editor frame reads spawn_y directly. Error when BOTH
            # frames land on wall; warn when exactly one does (ambiguous).
            if st.type == "level" and (st.level or "").startswith("custom/") and board is not None:
                boardw, boardh = board.sizeX, board.sizeY
                pieces_here = [(e.piece, tuple(e.at)) for e in st.enemies]
                if not any(c != "." for r in board.walls for c in r):
                    continue
                for i, hs in enumerate(st.heroSpawns):
                    if not (0 <= hs[0] < boardw and 0 <= hs[1] < boardh):
                        continue
                    g = board.walls[boardh - 1 - hs[1]][hs[0]] != "."
                    ed = board.walls[hs[1]][hs[0]] != "."
                    if g and ed:
                        probs.error(stp, f"heroSpawn[{i}] {tuple(hs)} lands on wall in both frames")
                    elif g or ed:
                        probs.error(stp, f"heroSpawn[{i}] {tuple(hs)} lands on wall in one "
                                    "placement frame (game/editor disagreement)")
                # E13 [editor count=10 with 1x1 checks]: the editor checks the
                # 2x2 footprint [y, y+1] x [x, x+1] of every Medium piece in both
                # frames ("across a wall"). Wall-or-off-board in either frame
                # where both frames agree = defective; single-frame = warned.
                for pid, (x, y) in pieces_here:
                    footprint = [(x + dx, y + dy) for dy in (0, 1) for dx in (0, 1)]
                    if pid == "2x2Exit" or True:
                        gf_bad = []
                        ed_bad = []
                        off = []
                        def _ring(fx, fy):
                            return fx in (0, boardw - 1) or fy in (0, boardh - 1)
                        for fx, fy in footprint:
                            if not (0 <= fx < boardw and 0 <= fy < boardh):
                                off.append((fx, fy))
                                continue
                            if board.walls[boardh - 1 - fy][fx] != "." or _ring(fx, fy):
                                gf_bad.append((fx, fy))
                            if board.walls[fy][fx] != "." or _ring(fx, fy):
                                ed_bad.append((fx, fy))
                        # editor frame = the editor's own checker (its warnings
                        # counted 1:1 with these); game frame = runtime visuals,
                        # informational unless fully embedded.
                        if off:
                            probs.error(stp, f"piece {pid} at ({x}, {y}): footprint "
                                             f"{off} is off the board")
                        elif ed_bad:
                            probs.error(stp, f"piece {pid} at ({x}, {y}): footprint on wall "
                                             f"in editor frame {ed_bad} (editor: across a wall)")
                        if gf_bad and not ed_bad:
                            level = "error" if len(gf_bad) >= 3 else "note"
                            getattr(probs, level)(stp, f"piece {pid} at ({x}, {y}): footprint "
                                                  f"touches wall in game frame {gf_bad} "
                                                  "(runtime visual; alley-gaps are design)")
                        continue                # E12 [Galath Problems panel: "Part of it is off the Board /
                # can't be walked on"]: 2x2Exit spans [y, y+1] x [x, x+1] from
                # the anchor (footprint convention proven: east (127,65) and
                # south (62,127) flagged, north (62,0) clean). Every footprint
                # cell must be on-board and wall-free in both frames.
                if pid == "2x2Exit":
                    for dy in (0, 1):
                        for dx in (0, 1):
                            cells = [(x + dx, y + dy)]
                            for cxx, cyy in cells:
                                if not (0 <= cxx < boardw and 0 <= cyy < boardh):
                                    probs.error(stp, f"2x2Exit at ({x}, {y}): "
                                                 f"footprint cell ({cxx}, {cyy}) is off the board")
                                    break
                                g = board.walls[boardh - 1 - cyy][cxx] != "."
                                ed = board.walls[cyy][cxx] != "."
                                if g or ed:
                                    probs.error(stp, f"2x2Exit at ({x}, {y}): footprint"
                                                 f" cell ({cxx}, {cyy}) blocked"
                                                 f" (game={g}, editor={ed})")
                    g = board.walls[boardh - 1 - y][x] != "."
                    ed = board.walls[y][x] != "."
                    if g and ed:
                        probs.error(stp, f"piece {pid} at ({x}, {y}) stands on wall in both frames")
                    elif g or ed:
                        probs.error(stp, f"piece {pid} at ({x}, {y}) stands on wall in one "
                                     "placement frame (game/editor disagreement)")
            occupancy: dict[tuple[int, int], list[str]] = {}
            for es in st.enemies:
                _check(es.at[0], es.at[1], f"piece {es.piece}")
                occupancy.setdefault((es.at[0], es.at[1]), []).append(es.piece)
                if es.piece not in camp.piece_ids and es.piece not in V.BUILTIN_PIECES:
                    probs.error(stp, f"There is no Piece called '{es.piece}'")
                if es.interaction:
                    target = st.encountersFile or ""
                    encs = encs_by_file.get(target, [])
                    names = {e.name for e in encs}
                    if es.interaction not in names:
                        probs.error(stp, f"interaction '{es.interaction}' names no encounter "
                                         f"in {target or "the step's encountersFile"}")
            for (x, y), ids in occupancy.items():
                if len(ids) > 1:
                    probs.warn(stp, f"pieces overlapping at ({x}, {y}): {', '.join(ids)}")

            # piece inline interaction resolution done above; step encountersFile existence
            if st.encountersFile and st.encountersFile not in encs_by_file:
                probs.error(stp, f"encountersFile '{st.encountersFile}' missing")

    # flags referenced anywhere must be declared (a sweep over encounters text)
    all_flag_refs: set[str] = set()
    raw = "\n".join(fp.read_text() for fp in sorted((book / "encounters").rglob("*.enc")))
    for m in __import__("re").findall(r"flags\((?:set|unset|state|flags): \[([^\]]+)\]\)", raw):
        all_flag_refs.update(x.strip() for x in m.split(","))
    for sc in camp.scenarios:
        for req in sc.unlockRequirements:
            all_flag_refs.update(req.get("flags") or [])
        all_flag_refs.update(sc.disableScenarioWhenFlagsAreSet)
    for q in camp.quests:
        for og in q.objectiveGroups:
            for ob in og.get("objectives") or []:
                if ob.get("flag"):
                    all_flag_refs.add(ob["flag"])
    for fid in all_flag_refs:
        if fid and fid not in camp.flag_ids:
            probs.error("campaign.yaml", f"no flag called '{fid}' (referenced without a declaration)")

    return probs.errors, probs.warns + probs.notes


def main(argv: list[str]) -> int:
    book_dirs = [Path(a) for a in argv[1:]] if len(argv) > 1 else [
        p for p in sorted((ROOT / "books").glob("[A-Z]*")) if p.is_dir()]
    rc = 0
    for book in book_dirs:
        errors, notes = validate_book(book)
        print(f"== {book.name}: {len(errors)} errors, {len(notes)} warnings/notes")
        for p in errors + notes:
            print(f"  {p.level.upper():5} {p}")
        if errors:
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
