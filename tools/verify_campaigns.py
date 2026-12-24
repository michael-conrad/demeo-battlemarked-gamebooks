#!/usr/bin/env python3
"""Report the game's latest campaign-load results from its Player.log.

Surfaces the [UserCampaigns]-tagged per-book loaded lines, any "not loading"
per-node detail, and the "N loaded, M failed" summary. Root-agnostic: the log
path resolves at use time (argument or env BATTLEMARKED_PLAYER_LOG).

Usage: verify_campaigns.py [--log FILE] [--home HOME]
"""
import argparse, os, re, sys
from pathlib import Path

DEFAULT_MARKERS = ("[UserCampaigns]",)

def resolve_log(arg: str | None, home: str | None) -> Path:
    if arg:
        return Path(arg)
    env = os.environ.get("BATTLEMARKED_PLAYER_LOG")
    if env:
        return Path(env)
    home = Path(os.path.expanduser(home or "~"))
    return (home / ".steam/steam/steamapps/compatdata/3124340/pfx/drive_c/users/steamuser"
                 / "AppData/LocalLow/Resolution Games/Battlemarked/Player.log")

def main() -> None:
    ap = argparse.ArgumentParser(description="Read campaign-load results from the game's Player.log.")
    ap.add_argument("--log", help="Player.log path (default: per-machine Steam prefix, env BATTLEMARKED_PLAYER_LOG)")
    ap.add_argument("--home", help="home directory override for the default path (for staging/tests)")
    args = ap.parse_args()
    log = resolve_log(args.log, args.home)
    if not log.is_file():
        sys.exit(f"Player.log not found at {log} (set --log or BATTLEMARKED_PLAYER_LOG)")
    marker_counts = {}
    loaded_lines, not_loading_blocks, summaries = [], [], []
    lines = log.read_text(errors="replace").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if "[UserCampaigns]" not in line:
            i += 1
            continue
        marker_counts["[UserCampaigns]-tagged lines"] = marker_counts.get("[UserCampaigns]-tagged lines", 0) + 1
        if re.search(r"loaded '[0-9a-f]{32}' from", line):
            loaded_lines.append(line.strip())
        elif "not loading" in line:
            block = [line.strip()]
            j = i + 1
            while j < len(lines) and len(block) < 8 and not lines[j].startswith(("UnityEngine", "INFO", "Jade.Application")):
                if lines[j].strip():
                    block.append(lines[j].strip())
                j += 1
            not_loading_blocks.extend(block)
            i = j
            continue
        if re.search(r"\d+ loaded, \d+ failed", line):
            summaries.append(line[line.index("[UserCampaigns]"):].strip())
        i += 1
    print(f"log: {log}")
    for tag, n in marker_counts.items():
        print(f"{tag}: {n}")
    for s in dict.fromkeys(summaries):
        print("summary:", s)
    for l in loaded_lines[-10:]:
        print("loaded:", l)
    for b in not_loading_blocks:
        print("not-loading:", b)
    if not (loaded_lines or not_loading_blocks or summaries):
        print("(no UserCampaigns load-result lines found)")

if __name__ == "__main__":
    main()
