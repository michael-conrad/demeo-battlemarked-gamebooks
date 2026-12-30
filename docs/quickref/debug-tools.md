# Launch flags, feature toggles, and the in-game debug surface

Evidence tier: metadata strings (global-metadata.dat) + boot-log observables + corpus.
No `--help` exists (IL2CPP game; args parsed by UnityPlayer + app code). The game
echoes its complete command line at frame 1:
`[CoreFunctionality] — Command line args: <exe>, <arg>, …` — the ground truth for any
launch options you pass.

## Engine-level flags (UnityPlayer.dll, all confirmed in the binary)

- **`-logfile <path>`** — redirects this run's log. **Overwrites** the file each run;
  custom paths get no `Player-prev.log`-style rotation. Steam launch options shell the
  command on Linux, so `$(date +%m%d-%H%M%S)` works for per-run filenames. Windows
  paths resolve inside the Proton prefix's `drive_c`.
- `-force-d3d12` / `-force-vulkan` — renderer selection (diagnostics).
- `-nonvr` — app-parsed flag (observed consumed by the game; VR opt-out).
- also present: `batchmode`, `nographics`, `popupwindow`, `screen-width`,
  `single-instance`, `window-mode`, `adapter`.
- No game-meaningful `--help` or long flags: the only metadata "command line" consumers
  are Unity Localization's `CommandLineLocaleSelector` (logs
  `Found a matching locale({0}) for command line argument: {1}`) and VR-mode handling.

## Feature toggles file (dev surface) — RESOLVED location + parser behavior

At boot, `FeatureTogglesFactory` reads **`feature_toggles.txt`** from
**`%USERPROFILE%\AppData\LocalLow\Resolution Games\Battlemarked\feature_toggles.txt`**
(confirmed via strace on a genuine Steam launch, Dec 26 run: the open is logged with
its full mapped path, and the boot shows: `[FeatureToggles] found feature toggles from
file: <content>` → `Feature toggles to turn on from file: <tokens>` →
`Apply feature override (on): <each token>`).

- **Parser**: content is split into *single-word tokens* — hyphenated names break apart
  (`fidelity-debug-tools` → `fidelity`, `debug`, `tools`, each applied independently).
  One word per line; real toggle keys are therefore single tokens.
- The shipped build ships none, so toggles are off by default. Candidate keys so far:
  `fidelity-debug-tools` family (settings-section names), plus unconfirmed single-word
  candidates (`console`, `devtools`, `debugmenu`, `gameconsole`, `devmode`).

## In-game debug surface (Fidelity DebugTools)

- `DebugMenuAndConsoleToggler` (`Assets/RG/Code/GameView/Debug/…`) with
  **"Toggle with 'F2'"** hint: `ToggleDebugMenu`, `ToggleGameConsole`, `ToggleConsoleView`,
  `DebugLogger`, `CommandInterpreter` (a full console with `Command`/`CommandArg`s),
  and registered menu items incl. `AddRenderingAnalysisToolToDebugMenu`,
  `Frame Stats`/`Frametime`/`GPU frametime`, `AddScenePreviewToDebugMenu`.
- `Enable Logging in Devmode` — devmode-gated logging advanced setting.
- Testing tools (god mode, gold, kill-enemies; `testing-tools-*` UI keys, telemetry
  `god_mode_used`).
- **Gating hypothesis — now half-confirmed**: `FIDELITY_DEBUG=1` reaches the game process
  (verified via `/proc/<pid>/environ` on a real launch) yet opens nothing by itself —
  the bindings come alive when the **feature toggles file** carries the right token
  (boot applies overrides; F2 toggles `DebugMenuAndConsoleToggler`). Editor
  build may also expose F2 independently.

## Practical recipe (probe runs)

```
FIDELITY_DEBUG=1 %command% -logfile "C:\users\steamuser\Documents\Battlemarked\run_logs\run_$(date +%m%d-%H%M%S).log"
```

Logs land in a browsable folder (user symlink `~/Documents/Battlemarked/run_logs/`).
Per-run evidence preserved; `verify_campaigns.py` still reads the default
`Player.log` when `-logfile` is not passed.
