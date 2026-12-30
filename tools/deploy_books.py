#!/usr/bin/env python3
"""Deploy tracked game books into the live Battlemarked campaign folder.

One-way, repo-authoritative: books tracked in git (books/<Name>/campaign.yaml)
are copied; the instance's other folders are never touched, and nothing is
ever deleted unless --prune is passed. Resolves the per-machine campaign
folder at use time.

Usage:
  deploy_books.py [--target DIR] [--home HOME] [--prune] [BOOK ...]
Modes: name one or more books, or pass none to deploy all tracked books.
--prune additionally removes files under each deployed book that no longer
exist in the repo copy (e.g. deleted probe levels — the loader scans every
.lvl in the book folder, so stale files keep the whole book rejected).
Exit 0 with the copied set reported; non-zero on any refusal (reason printed).
"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

def repo_root() -> Path:
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit("deploy_books must run inside the repository")
    return Path(out.stdout.strip())

def tracked_books(root: Path) -> dict[str, Path]:
    out = subprocess.run(["git", "-C", str(root), "ls-files", "books/*/campaign.yaml"], capture_output=True, text=True)
    books: dict[str, Path] = {}
    for line in out.stdout.splitlines():
        rel = Path(line)                      # books/<Name>/campaign.yaml
        books[rel.parent.name] = root / rel.parent
    return books

def resolve_target(arg: str | None, home: str | None) -> Path:
    if arg:
        return Path(arg)
    home = Path(os.path.expanduser(home or "~"))
    return (home / ".steam/steam/steamapps/compatdata/3124340/pfx/drive_c/users/steamuser"
                 / "Documents/Battlemarked/Campaigns")

def main() -> None:
    ap = argparse.ArgumentParser(description="Deploy tracked books to the game instance (copy-only; --prune to remove stale files).")
    ap.add_argument("books", nargs="*", help="book folder names under books/ (default: all tracked)")
    ap.add_argument("--prune", action="store_true",
                    help="also delete deployed files that the repo no longer has")
    ap.add_argument("--target", help="campaign folder (default: per-machine Steam prefix, resolved at use time)")
    ap.add_argument("--home", help="home directory override for the default target (for staging/tests)")
    args = ap.parse_args()

    root = repo_root()
    books = tracked_books(root)
    if not books:
        sys.exit("no tracked books found (books/*/campaign.yaml in git index)")

    requested = args.books or sorted(books)
    unknown = [b for b in requested if b not in books]
    if unknown:
        sys.exit(f"refused: not tracked book(s) in this repo: {', '.join(unknown)}")

    target = resolve_target(args.target, args.home)
    copied = []
    pruned = []
    for name in requested:
        src = books[name]
        if not (src / "campaign.yaml").is_file():
            sys.exit(f"refused: books/{name} has no campaign.yaml")
        dst = target / name
        target.mkdir(parents=True, exist_ok=True)
        if dst.exists() and not dst.is_dir():
            sys.exit(f"refused: target exists and is not a folder: {dst}")
        # copy-over replaces files only; foreign content inside the book's target folder survives (never deleted)
        shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git*"))
        if args.prune:
            src_rel = {p.relative_to(src) for p in src.rglob("*") if p.is_file()}
            for p in list(dst.rglob("*")):
                if p.is_file() and p.relative_to(dst) not in src_rel:
                    p.unlink()
                    pruned.append(f"{name}:{p.relative_to(dst)}")
        copied.append(name)
    print("deployed:", ", ".join(copied))
    if pruned:
        print("pruned (no longer in repo):")
        for rel in pruned:
            print("   -", rel)

if __name__ == "__main__":
    main()
