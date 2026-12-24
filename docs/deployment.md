# Deployment + per-machine locations

Per-machine facts (never committed anywhere in this repo): the game's campaign folder and Player.log resolve at use time.

- Campaigns folder (Steam): the Proton prefix's `drive_c/users/steamuser/Documents/Battlemarked/Campaigns/`
- Player.log: `AppData/LocalLow/Resolution Games/Battlemarked/Player.log` in the same prefix (env var `BATTLEMARKED_PLAYER_LOG` accepted by tools)

Deploy: `python3 tools/deploy_books.py [books...] --target <dir>` or `--home <home>` to derive the default. Copies tracked books only; refusals: untracked names, campaign.yaml-less folders; never deletes instance content.

Verify: `python3 tools/verify_campaigns.py` — reports the latest UserCampaignLoader load result: [UserCampaigns]-tagged per-book "loaded '<guid>' from '<path>'" lines, "not loading '<path>':" blocks (per-node reference detail), and the "N loaded, M failed" summary. Observed validation behaviors: missing flag/piece references abort load with exact per-node references; schema is migrated by the game on load (19→24 observed); the editor's UI warnings (quests not started, piece placement collisions) do not appear in the log — check the editor UI before relying on load-green.
