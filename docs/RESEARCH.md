# Reverse-engineering notes

All addresses are for **LEGO Star Wars II: The Original Trilogy, PC version 1.0** (`LegoStarWarsII.exe`, image base
`0x400000`, sha1 `d357be36ff8e1688d1a9e4104d52ff12f06f9779`). There are no symbols: names such as `FUN_004c1900`
are Ghidra's automatic names, and every meaning below was inferred from code and from live experiments. Treat
them as working hypotheses.

Work was done on Linux (CachyOS, Lutris, GE-Proton, DXVK) with the game running, and every visible change was
checked in-game by a human player.

## 1. Setup and method

- The executable is not encrypted, so it can be imported into Ghidra directly (headless, with
  `GHIDRA_HEADLESS_MAXMEM=8G`; the default 2 GB runs out of memory). `tools/ghidra/Decomp.java` decompiles the
  functions containing given addresses.
- **SecuROM leftovers.** The 1.0 exe still contains the copy protection's "stolen bytes": some instructions were
  moved out of their function, which now jumps through a pointer in the `.rld` section, runs the moved
  instruction somewhere else and jumps back. Example: `0x4B9AD8 jmp [0x407DD80]` → `0x42ED64` → back to
  `0x4B9ADF`. In the file these pointers are not resolved, so static analysis breaks there. Read the code from
  the running process (`/proc/<pid>/mem`) instead; all disassembly below was taken that way.
- Live experiments: values and code are written into the running game through `/proc/<pid>/mem`, pausing it with
  SIGSTOP/SIGCONT around code writes. Needs `sudo sysctl kernel.yama.ptrace_scope=0` (resets at reboot).
- Code caves: the end of `.text` (`0x5DC1BF`–`0x5DD000`) is zero-filled and executable.
- The game keeps its settings in `drive_c/users/<user>/AppData/Local/Lucasarts/LEGO Star Wars II/nuconfig.txt`
  (`NU_PCRESW`, `NU_PCRESH`, `NU_PCWIDESCREEN`). It rewrites the file when it exits, so edit it only while the
  game is closed.

## 2. Camera and aspect ratio

Reference: SagaTweaks' `FixAspect` for The Complete Saga (TCS). In TCS the per-frame camera setup `sub_565470`
hardcodes 9/16 for every widescreen ratio; SagaTweaks sets aspect = 1/ratio and keeps the 16:9 field of view, so
the world widens sideways and the UI stays a centered 16:9 layout.

LSW II has the same function: **`FUN_004c1900`**, called every frame.

| Item | Address / value |
|---|---|
| Camera pointer | `[0x3733060]`; `+0x40` field of view (radians), `+0x44` aspect (height / width) |
| Settings | `0x370E610` if `FUN_004873c0() == 5`, else `0x370DC04`; aspect mode byte at `+0x0A` |
| Mode 0, 4:3 | aspect 0.75, FOV 0.75 |
| Mode 1, 16:9 | aspect **0.5625** (immediate of `mov ecx, 0x3F100000` at `0x4C1A32`, value at `0x4C1A33`), FOV 0.65625 |
| Mode 2, 16:10 | aspect 0.625 (`mov ecx, 0x3F200000` at `0x4C19AF`), FOV 0.6875 |
| Custom FOV | flag byte `[0x33ABB39]`, lens `[0x33ABB40]` → `FUN_00553ae0` |
| Then | `FUN_00506f70(mode)` (text layout for the mode) |

Unlike TCS there is no "from screen resolution" mode. Strings `NU_PCWIDESCREEN`, `%s 16:9`, `%s 16:10` belong to
the options.

**Fix (verified):** in 16:9 mode, replace 0.5625 with height / width of the window. 2560x1080 → 0.421875,
5120x1440 → 0.28125. The world keeps its proportions and shows more at the sides. The HUD keeps its centered
16:9 layout because it is drawn with its own fixed 16:9 projection.
Live tool: `tools/research/aspect_live.py PID W H | revert | status`.

## 3. Flying studs ("fly to the counter" effect)

Symptom with the camera fix: a collected stud jumped sideways before flying to the counter; after the first
attempt at a fix it also shrank.

Path:
1. The award function `FUN_004b9ad0` (SecuROM stub; live code from `0x4B9ADF`) sets the HUD target
   (x = ±`[0x64D628]` 0.65 by player, y from `[0x64D62C]` + `[0x64D650]`) and calls
   `FUN_004b0ef0(0, stud, [0x36FE0B0], &target, ..., flags 0x12D, ...)`. `0x12D` is the stud flag set, the same
   as in TCS.
2. Effect table: **128 records × 0xA0 at `0x36FE120`**. Fields found with `tools/research/fx_watch.py` (polls the
   table from outside): `+0x04` name, `+0x24` and `+0x3C` start position (world), `+0x30` target (HUD units),
   `+0x48` / `+0x4C` start point in camera units, `+0x60` start size, `+0x64` progress 0..1, `+0x7C` flags,
   `+0x8D` active, `+0x8E` "start converted", `+0x94` type.
3. Who writes `+0x48`: a hardware watchpoint on the next free records (`tools/research/watch_fx.py`, gdb) caught
   `0x58FF54` (point × matrix) inside `FUN_005532e0`, called at `0x4B165F` from the loop at `0x4B1636`
   (`esi` = record + 0x3C). Right after it, the size is computed: a second point (centre + camera right
   `[0x3732EB8..EC0]` × radius `[esi+0x20]`) is projected at `0x4B16F1`, and
   size = |x_centre − x_edge| × `[0x64D60C]` (0.525) → `+0x60`.

**Fix (verified):** at `0x4B1728` (`mov dword [esi+0x14], 1.0`, reached on every path), scale start x
(`+0x48`) and start size (`+0x60`) by **K = ratio / (16/9)** (1.333 at 21:9, 2.0 at 32:9). Do not scale y: that made
the stud jump down. Live tool: `tools/research/stud_flight_live.py PID apply KX KY | kx | ky | revert | status`.

Dead ends, in order:
- K = 0.75 (the inverse): no improvement. The direction was confirmed only by trying both.
- Hooking right after the first projection (`0x4B1664`): fixed the position but broke the size, because the
  size is the difference with a second, unscaled point. The stud shrank when collected.
- Scaling y as well: the stud jumped down.

## 4. HUD text

Symptom at 32:9: the stud counter was far from the character portrait. Icons are in the 16:9 HUD space; text is
placed in fractions of the real screen width.

- Text draw: **`FUN_00505a70(str, x, y, ...)`**, 59 callers, x and y centred (range −2..2). Its first
  instruction is a SecuROM stolen jump: `0x505A70 jmp 0x55FDE6` → `mov eax, [0x407E1BC]` (0x1634, the stack frame
  size for `__chkstk` at `0x5CBEB0`) → `jmp 0x505A75`. This is why a byte search for `mov eax, imm; call __chkstk`
  did not find it.
- A second text function, `FUN_005064f0` (81 callers, stolen jump to `0x511854`), was not needed so far.
- Found through the HUD layout table around `0x64D600` (0.65, 0.61, 0.375, ...): the HUD draw code at
  `0x4B3F00`–`0x4B4400` reads it and calls `0x505A70`.

**Fix (verified):** redirect the stolen jump to a cave that does `x *= (16/9) / ratio` (0.5 at 32:9), then the
moved `mov eax, [0x407E1BC]`, then `jmp 0x505A75`. Live tool: `tools/research/text_live.py PID apply K | k | revert |
status`.

## 4b. Icons placed next to a text

Symptom with the text fix: in the cantina the stud counter is drawn as coin, digits, coin, and the coins overlapped
the digits. The text draw stores the measured text size in `[0x374E9E4]` (and `[0x374E9E0]`); the HUD reads it twice
to place the coins, at `0x4B3041` and `0x4B30C2` (`fld dword [0x374E9E4]`). The size is in fractions of the real
screen width and the coins are in the 16:9 HUD space, so on a wider screen they end up too close.

**Fix (verified at 3840x1080):** each read becomes `call stub; nop`, the stub does `fld [0x374E9E4]; fmul [K]; ret`
with K = ratio / (16/9). The same fix as SagaTweaks' text-width reads in TCS. Live tool:
`tools/research/textwidth_live.py`.

## 4c. Resolutions the game "rejects" (Linux / Proton only)

The game looks the configured width x height up in the adapter modes and creates the device; if that fails it
retries 640x480 at 60 Hz (`FUN_005a8090`, the fallback at `0x5A88BF`). 3840x1080 always fell back.

`tools/modes/modes.c` lists `EnumDisplaySettings` and `IDirect3D9::EnumAdapterModes`. Run in the game's prefix with
GE-Proton 11-14, it showed that **Proton's own list of fullscreen modes has no 3840x1080** (it has the native
5120x1440 and fixed sizes such as 2560x1080, 2560x1440, 1920x800). So any D3D9 game falls back; on Windows the real
driver list is used. `NU_PCREFRESH 0` does not help.

Fix, no code: add the mode with GE-Proton's environment variables (Lutris: game options, system, environment):

```
WINE_FULLSCREEN_FSR=1
WINE_FULLSCREEN_FSR_CUSTOM_MODE=3840x1080
```

Verified with `modes.c` (3840x1080 at 60 and 120 Hz appears) and in game. The game stays at the monitor's real
refresh rate under Proton (`NU_PCREFRESH` is ignored); cap it with `DXVK_FRAME_RATE=60` if needed.

## 5. Patch set (implemented in `src/trilogytweaks.c`)

| Site | Original | Patch |
|---|---|---|
| `0x4C1A33` | float 0.5625 | height / width |
| `0x4B1728` | `c7 46 14 00 00 80 3f` | jmp cave: `+0x48` ×= K, `+0x60` ×= K, then the original mov |
| `0x505A70` | `e9` → `0x55FDE6` | jmp cave: `[esp+8]` ×= (16/9)/ratio, `mov eax,[0x407E1BC]`, `jmp 0x505A75` |
| `0x4B3041`, `0x4B30C2` | `d9 05 e4 e9 74 03` | `call` stub: `fld [0x374E9E4]; fmul [K]; ret`, K = ratio/(16/9) |

During the live tests the patch code lived in the zero-filled end of `.text` (`0x5DC800`, `0x5DC880`, `0x5DCA40`). In
the `.asi` the routines (`StudStub`, `TextStub`, `WidthStub`) are inside the DLL and read the factors from its own
data, so nothing is written into the executable's free space. Every 200 ms the mod reads the back buffer size from
the present parameters (`0x36EC0B0`, `0x36EC0B4`), and when the ratio changes it rewrites the camera immediate and the
factors. On wide screens it keeps the 16:9 mode byte (settings `+0x0A` at `0x370E610` and `0x370DC04`) at 1, because
all fixes are written for that mode. Narrower than 1.47 (4:3, 5:4) it restores 0.5625 and sets the factors to 1.

Note for live patching: `.text` is read-only at run time. Writing through `/proc/<pid>/mem` bypasses that, but code
in a cave must never store into `.text` (an early contact-velocity cave did and crashed the game).

Verified with the `.asi` (no live patching) at 3840x1080: log `Ratio 3.5556: camera aspect 0.28125, HUD factor
2.0000`, world, HUD, cantina counter and flying studs correct.

## 6. Open items

- Cutscenes and title screen: in TCS both needed their own fix (cutscene FOV ratio, title-level projection).
- **Frame rate (paused):** the engine already uses a measured dt (`[0x36F5EB0]`, measured by `FUN_005a95f0`,
  capped at 5/60 by `FUN_005a68d0`); the 60 fps cap was only vsync. Under Proton the display stays at the monitor's
  refresh, so the game has always run at 120 fps on a 120 Hz screen. Found so far at 120 fps: push blocks do not
  slide (fine at 60). Push logic at `0x4928C0`: contact test `FUN_004899f0` (needs the per-frame contact flag
  `+0xF2E`), timer `+0xD04 += 2*dt`, engaged above 0.25. A fast poll (`tools/research/push_watch.py`) shows `+0xF2E`
  alternating every frame at 120 fps, even when walking. The contact-velocity port of SagaTweaks
  (`asm/velrebuild.s`, at the hero mover's `call 0x590260` at `0x41F190`) helped only a little. Next step: record
  the same at 60 fps and compare. SagaTweaks' `src/framerate.c` and `docs/AUDIT.md` remain the map.
- LSW II imports `d3dx9_30.dll`; if it compiles shaders at run time like TCS, complete-tweaks' shader fix may port.
- Configurable HUD width (as SagaTweaks' `HudWide`): needs every HUD element moved separately; not planned.

## 7. Tools

| File | Purpose |
|---|---|
| `tools/research/aspect_live.py` | Camera aspect, live. |
| `tools/research/stud_flight_live.py` | Flying-stud start x / size, live. |
| `tools/research/text_live.py` | Text x scaling, live. |
| `tools/research/fx_watch.py PID SECS OUT` | Log flying-effect records from outside, no ptrace stop. |
| `tools/research/watch_fx.py` | gdb: hardware watchpoint on the next free effect records (who writes the start point). |
| `tools/research/dump_text.py`, `xref.py` | Copy code from a running process into an exe copy; list code references. |
| `tools/ghidra/Decomp.java` | Headless Ghidra post-script. |

Never commit game executables or dumps.
