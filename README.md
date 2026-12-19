# trilogy-tweaks

> **Made with AI.** All the technical work in this repository was done by Claude, Anthropic's AI assistant: the
> reverse engineering, the code and the documentation. We worked on the live game together: I tested every step and
> decided how it had to turn out, and the result is what I was after. I did not review the code in detail; I am a
> programmer, but not a specialist in low-level/x86 or game modding. That is why I left everything needed to check,
> rebuild or improve the work here, in case someone with that experience wants to review it or take it further. See
> [docs/RESEARCH.md](docs/RESEARCH.md).

**English** · [Español](README.es.md)

**trilogy-tweaks** is a widescreen fix for **LEGO Star Wars II: The Original Trilogy** (PC, 2006, version 1.0). It is
based on [SagaTweaks](https://github.com/rootBrz/SagaTweaks), a patch for The Complete Saga: both games use the same
TT Games engine.

The game only knows 4:3, 16:9 and 16:10 and stretches anything wider. With trilogy-tweaks the picture follows the
real shape of your screen (21:9, 32:9, any shape). The world widens sideways, while the HUD, text and menus stay in
a centred 16:9 layout, so nothing is stretched or spread out.

## What it does

### Wide screens

| Fix | Result | Tested |
|---|---|---|
| Camera | The world keeps its proportions and shows more at the sides (Hor+) | 2560x1080 (21:9), 3840x1080 and 5120x1440 (32:9) |
| HUD and text | Stay in a centred 16:9 area, each text next to its icon | 32:9 |
| Flying studs | A collected stud flies to the counter from where it was, at its size | 21:9, 32:9 |
| Icons next to a text | The cantina stud counter keeps its coin, digits, coin spacing | 32:9 |

On 4:3 and 5:4 screens the game is left as it is.

## Other versions

This mod is made for the version given in the requirements. If the mod does not recognise the executable, it changes
nothing and says so in the log. For any other version, the code is open: the addresses and how each one was found are
in [docs/RESEARCH.md](docs/RESEARCH.md), so it can be adapted, by hand or with the help of an AI.

## Installation

There are no releases to download yet, so for now you have to build it from source (see
[Building from source](#building-from-source)). Ready-to-use releases are planned.

Requirements:
- **LEGO Star Wars II: The Original Trilogy, PC version 1.0** (`LegoStarWarsII.exe`). Other versions are detected
  and left alone (see the log).
- An ASI loader: [Ultimate ASI Loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader), Win32 build, renamed to
  **`dinput8.dll`** (the game loads DirectInput 8).

Steps:
1. Build `TrilogyTweaks.asi` and `TrilogyTweaks.ini` (see [Building from source](#building-from-source)).
2. Copy `dinput8.dll`, `TrilogyTweaks.asi` and `TrilogyTweaks.ini` into the game folder, next to
   `LegoStarWarsII.exe`.
3. In the game's options, turn **widescreen on** (`NU_PCWIDESCREEN 1` in `nuconfig.txt`). The mod also forces it on
   wide screens.
4. Start the game. `TrilogyTweaks.log` shows up next to the `.asi`. It should say `Installed` and the ratio it found,
   for example `Ratio 3.5556: camera aspect 0.28125, HUD factor 2.0000` at 32:9.

To uninstall, delete `TrilogyTweaks.asi`.

### Linux / Steam Deck (Proton, Lutris)

- **Load the ASI loader.** Wine only uses a native `dinput8.dll` if you tell it to. Add this environment variable (Lutris:
  game options, system options, environment variables; Steam: launch options `WINEDLLOVERRIDES="dinput8=n,b" %command%`):
  ```
  WINEDLLOVERRIDES=dinput8=n,b
  ```
- **Missing resolutions.** Proton offers games its own list of fullscreen modes, which may lack your resolution
  (3840x1080 on a 5120x1440 monitor, for example); the game then falls back to 640x480. This is not a problem of the game or
  the mod. Add the mode with GE-Proton:
  ```
  WINE_FULLSCREEN_FSR=1
  WINE_FULLSCREEN_FSR_CUSTOM_MODE=3840x1080
  ```
- **Frame rate.** Under Proton the game runs at the monitor's real refresh rate (120 fps on a 120 Hz screen, whatever
  `NU_PCREFRESH` says), and some mechanics break above 60 fps (push blocks do not slide). Cap it:
  ```
  DXVK_FRAME_RATE=60
  ```
- The game's settings are in `drive_c/users/<user>/AppData/Local/Lucasarts/LEGO Star Wars II/nuconfig.txt`
  (`NU_PCRESW`, `NU_PCRESH`). The game rewrites the file when it exits, so edit it with the game closed.

## Settings (`TrilogyTweaks.ini`)

```ini
[TrilogyTweaks]
AspectRatio = auto
```

| Value | Meaning |
|---|---|
| `auto` (default) | The shape of the game's resolution. It follows resolution changes made in the options menu. |
| `16:9`, `16:10`, `21:9`, `32:9`, any `width:height` (e.g. `3840:1080`) | Forces that shape. |
| a number, e.g. `2.37` | Forces that width / height ratio. |

Forcing a shape other than your screen's makes the picture look stretched; it is meant for windowed play or
testing.

## Building from source

On Arch / CachyOS:

```sh
sudo pacman -S mingw-w64-gcc python
make          # builds TrilogyTweaks.asi
make dist     # dist/TrilogyTweaks-1.0.zip: TrilogyTweaks.asi, TrilogyTweaks.ini, README.md, LICENSE
```

On other systems any i686 MinGW-w64 toolchain works. All of trilogy-tweaks is in `src/trilogytweaks.c`, and the
patch code (small x86 routines) is written inline in the same file.

## How it works (short version)

- `.asi` files are ordinary Windows DLLs with a different extension; the ASI loader (`dinput8.dll`) loads every
  `.asi` in the folder.
- The game has three aspect modes, each with a fixed camera aspect (4:3 0.75, 16:9 0.5625, 16:10 0.625), set every
  frame by the camera setup `FUN_004c1900`. In 16:9 mode the mod writes the real height / width instead.
- The HUD is drawn with a fixed 16:9 projection, so it stays a centred 16:9 layout. Three things did not follow
  and are corrected with K = ratio / (16/9):
  - text is placed in fractions of the real screen width: its x is scaled by 1 / K;
  - the "fly to the counter" effect computes its start point and size with the world camera: start x and size are
    scaled by K;
  - icons placed next to a text use the measured text size, which is scaled by K.
- The mod checks the original bytes at every patched address first and does nothing if they differ. Every 200 ms
  it reads the game's back buffer size and updates the factors when the shape changes.

Details, addresses and how each one was found are in [docs/RESEARCH.md](docs/RESEARCH.md).

## Planned (not in this version)

These are planned for future versions; they are not dropped.

- **Frame rates above 60 fps** without breaking physics and timers, like SagaTweaks does for The Complete Saga. The
  engine already uses a measured frame time, so most of the game works at 120 fps, but some mechanics do not: push
  blocks do not slide. First findings are in [docs/RESEARCH.md](docs/RESEARCH.md).
- **Stutter** in some places (the first level in particular). [complete-tweaks](https://github.com/MathiusSolis/complete-tweaks)
  already fixes it in The Complete Saga.
- **Cutscenes and the title screen** were not checked in detail at very wide ratios; in The Complete Saga both
  needed their own fix.
- A **camera field-of-view (FOV)** setting. On very wide screens the game can feel zoomed in; the FOV setting
  pulls the camera back a little so you see more around you.

## Repository layout

```
src/trilogytweaks.c     the mod: checks the game, reads the INI, writes the patches, follows the resolution
TrilogyTweaks.ini       default configuration
asm/velrebuild.s        frame-rate experiment (contact velocity), not used by the mod
tools/research/         scripts used while reverse engineering, on Linux, against the running game
tools/modes/modes.c     lists the display modes Windows / Direct3D 9 report (used to find the Proton mode issue)
tools/ghidra/           headless Ghidra script used to decompile functions
docs/RESEARCH.md        reverse-engineering notes and findings
```

## Bugs and contributing

If you find a bug, something that does not work well or a new problem in the game, for example at high frame rates, open
an [issue](https://github.com/MathiusSolis/trilogy-tweaks/issues) in this repository. It helps a lot to say:
- in which level it happens, and when;
- your frame rate, and whether you play on Windows or Linux;
- whether it also happens without the mod;
- the mod's log file (`TrilogyTweaks.log`).

If you want to fix it yourself, pull requests are welcome. The idea is to gather the improvements here, so that they
are useful to everyone.

## Related

The same kind of engine fixes, done the same way, for the other games of the series:
- LEGO Star Wars (2005): [lsw-tweaks](https://github.com/MathiusSolis/lsw-tweaks).
- LEGO Star Wars: The Complete Saga: [complete-tweaks](https://github.com/MathiusSolis/complete-tweaks).
- LEGO Pirates of the Caribbean: [pirates-tweaks](https://github.com/MathiusSolis/pirates-tweaks).
- LEGO Indiana Jones: The Original Adventures: [indy-tweaks](https://github.com/MathiusSolis/indy-tweaks).
- LEGO Indiana Jones 2: The Adventure Continues: [indy-adventures-tweaks](https://github.com/MathiusSolis/indy-adventures-tweaks).
- LEGO Batman 2: DC Super Heroes: [lego-batman2-tweaks](https://github.com/MathiusSolis/lego-batman2-tweaks).
- The LEGO Movie Videogame: [lego-movie-tweaks](https://github.com/MathiusSolis/lego-movie-tweaks).
- LEGO Jurassic World: [lego-jurassic-world-tweaks](https://github.com/MathiusSolis/lego-jurassic-world-tweaks).
- LEGO Marvel's Avengers: [lego-marvel-avengers-tweaks](https://github.com/MathiusSolis/lego-marvel-avengers-tweaks).
- LEGO Marvel Super Heroes: [lego-marvel-super-heroes-tweaks](https://github.com/MathiusSolis/lego-marvel-super-heroes-tweaks).
- LEGO Harry Potter: Years 5-7: [lego-harry-potter-years-5-7-tweaks](https://github.com/MathiusSolis/lego-harry-potter-years-5-7-tweaks).
- LEGO Harry Potter Collection: [lego-harry-potter-collection-tweaks](https://github.com/MathiusSolis/lego-harry-potter-collection-tweaks).

## Credits

- [SagaTweaks](https://github.com/rootBrz/SagaTweaks) by rootBrz: its aspect-ratio work in The Complete Saga showed
  where to find the same code in LEGO Star Wars II. No SagaTweaks code is included.
- [Ultimate ASI Loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader) by ThirteenAG.
- Tools: Ghidra, capstone, gdb, Linux `perf`, GNU binutils / MinGW-w64.

## License

GPL-3.0-only, see [LICENSE](LICENSE). LEGO, Star Wars and the game belong to their respective owners. This
repository contains no game files.
