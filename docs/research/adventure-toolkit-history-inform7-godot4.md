# Research card — Inform 7 in Godot 4 (GDScript port) \+ Apple ][ toolkit origins

Date: 2026-12-27 · Tier: **online** · Origin question: which Apple ][ adventure toolkits existed (A), and can Inform 7 + an LLM-directed storyline run in Godot 4 via GDScript (B).

## A. Apple ][ adventure-building toolkits

| Toolkit | Publisher / Author | Year | Produced |
|---|---|---|---|
| Eamon | Donald Brown, public domain | 1980 | Text adventures w/ shared character; ~250 adventures ("perhaps the first adventure game construction set") |
| The Quill (US: AdventureWriter) | Gilsoft / CodeWriter | 1983–84 | Text adventures (verb–noun parser); add-on: The Illustrator |
| Adventure Master | Christopher Chance / CBS | 1984 | Text adventures with built-in graphics; rooms/passages/objects/magic words |
| Adventure Creator | Dale Disharoon / Spinnaker | 1984 | Kid-oriented room/hallway editor + random generator |
| Adventure Construction Set | Stuart Smith / EA | 1984 (II 1985) | Tile-based graphical adventures; Auto-Construct; quotas |
| Adventure Writer | SJS Software (Einstein Compiler) | 1990 | Text adventures; user-group distribution |

Sources: Wikipedia (Eamon, The Quill, Adventure Master, ACS, GAC-not-on-II), MOCAH Adventure Master manual PDF, IA softwarelibrary_apple (all disks above), MobyGames 21143.

## B. Inform 7 → Godot 4

1. **Inform 7 is a C compiler** (github.com/ganelson/inform, Artistic-2.0, v10.1.2). English-like `.ni` source in → bytecode **story file** out (Glulx or Z-machine). The compiler never runs in the game — same reason you don't ship GCC in a game.
2. **No Inform↔Godot code exists.** GitHub searches (inform / glulx / z-machine × godot / GDScript): 0 real hits. Nothing off-the-shelf to convert exists for this specific pairing.
3. **The GDScript port is the interpreter** — glulxe file-by-file port table (measured 2026-12-27):

   | glulxe file | lines (C) | GDScript action |
   |---|---|---|
   | main.c | 212 | VM init: story file → PackedByteArray |
   | exec.c | 1,373 | interpreter loop + opcode dispatch (`match`) |
   | operand.c | 693 | operand fetch helpers |
   | vm.c | 418 | VM state + read32/write32 (32-bit mask) |
   | glkop.c | 1,526 | `_glk_dispatch` → Glk shim signals |
   | funcs.c | 312 | stack frames / calls |
   | heap.c | 481 | VM dynamic memory allocator |
   | string.c | 893 | compressed-string decoder |
   | serial.c | 1,399 | save/restore via FileAccess |
   | search.c | 266 | search opcode helper |
   | gestalt.c | 97 | feature-bit stub |
   | accel.c / float.c | 692 / 300 | optional, phase 2 |
   | debugger.c, profile.c, glulxdump.c, platform glue | skipped | Godot replaces startup/OS layer |

   Core = **7,670 lines C** → ~6–8k GDScript, plus the **Glk shim written fresh** (~20 entry points: text windows, char/line input events, file saves) ≈ 1.5–2k GDScript. Structure change: C's blocking loop → `while running: var ev = await glk.select()`. Milestones: M0 memory map matches `glulxdump` → M1 no-input story runs → M2 playable room with input → M3 save/restore → M4 turn-diff fuzzer vs the compiled glulxe binary (deterministic VM ⇒ divergence is bisectable). Smaller alternate source if the I7 project compiles to Z8: ifvms.js `zvm` (4,529 lines JS). Map rules: pointers → indices, structs → Dictionaries, opcode switch → `match`, memory → PackedByteArray with 32-bit masks.
4. **Pipeline:** LLM/user writes `.ni` → `inform7` CLI or Docker image (alanbchristie/inform-compiler) → `story.ulx` → GDScript interpreter plays it.

One-line answer: *no existing Inform×Godot code; the lever is porting the small MIT-licensed interpreter (glulxe or ifvms zvm) into GDScript and compiling I7 offline.*

**Follow-up (2026-12-27):** requirements resolved = graphics + sound support (Glk multimedia surface verified: image selectors 0x00E0–0x00EC, sound 0x00F0–0x00FF, `wintype_Graphics = 5`, gestalt Sound/Graphics set from cheapglk source); delivery = **new addon repo `/home/muksihs/git/inform7-godot`** (first commit `c0883ff`), structured as a **submodule** (`addons/glulxe_gd/` mount, no Godot project files inside), with: file spec, verified Glk shim API spec, glulxe port notes (7,670-line core table), roadmap M0–M7 (roadmap.yaml twin), example test game = **Cloak of Darkness** (Emily Short & Graham Nelson I7 port of Roger Firth's demo, source captured verbatim from mipmip.org) + media smoke story gating the audio/graphics milestones. **Parent dev repo also initialized** (same day, `inform7-godot-dev` @ `e8f2768`): Godot tooling rewritten/adopted from mukunum-akisuwok-mayuk (numbers game) — vendored **4.8-stable** editor binary (sha256-verified, tri-point pin), gdmcp 1.0.8 + godot_mcp plugin v1.0.8 (both provisioned, gitignored), `launch.sh` lifecycle (session fence, xvfb default, :9080 health check), gdmcp-primary authoring mandate; submodule mounted at `dev/addons/glulxe_gd`; import/setup sequence specced in its `docs/repo-setup.md`.
