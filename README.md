# TrilogyTweaks

> **Made with AI.** The reverse engineering, the patches, and this documentation were done by an AI
> assistant (Claude, by Anthropic), working live on the game with the author, who tested every step in-game
> and decided how the result should look and feel. The author is a programmer, but not a low-level/x86 or game
> modding specialist. Everything needed to check, rebuild or improve the work is in this repository, so that
> someone with that expertise can verify it or take it further. See [docs/RESEARCH.md](docs/RESEARCH.md).

Fixes for **LEGO Star Wars II: The Original Trilogy** (PC, 2006, version 1.0), in the spirit of
[SagaTweaks](https://github.com/rootBrz/SagaTweaks) for The Complete Saga (same TT Games engine family).

## Status: work in progress, no release yet

| Feature | State |
|---|---|
| **Widescreen**: the world follows the real window shape (Hor+), any ratio | Works, tested live at 2560x1080 (21:9) and 5120x1440 (32:9) |
| **HUD and text** kept in a centered 16:9 layout (text stays next to its icon) | Works, tested live at 32:9 |
| **Flying studs** start where the stud is, with its size | Works, tested live at 21:9 and 32:9 |
| Icons next to a text (cantina stud counter coins) keep their spacing | Works, tested live at 32:9 |
| Choosing the ratio in an `.ini` (`auto`, `16:9`, `16:10`, `21:9`, `32:9`, `W:H`) | Planned |
| Resolutions that fall back to 640x480 (e.g. 3840x1080) | Linux/Proton only, solved with two environment variables (below) |
| Cutscenes, title screen | To check |
| Frame rates above 60 without breaking physics or timers | Paused. Known: push blocks fail at 120 fps |

There is no `.asi` yet. The fixes were found and verified by patching the running game from Linux; the scripts
that do it are in `tools/research/`. The plan is one `.asi`, loaded by
[Ultimate ASI Loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader) as `dinput8.dll` (the game imports
`DINPUT8.dll`).

## Linux / Proton notes

- **Missing resolutions.** Proton offers games its own list of fullscreen modes, which may lack your resolution
  (3840x1080 on a 5120x1440 monitor, for example); the game then starts at 640x480. Add it in Lutris (game options,
  system, environment variables):
  ```
  WINE_FULLSCREEN_FSR=1
  WINE_FULLSCREEN_FSR_CUSTOM_MODE=3840x1080
  ```
- **Frame rate.** Under Proton the game runs at the monitor's real refresh rate (120 fps on a 120 Hz screen, whatever
  `NU_PCREFRESH` says). Push blocks do not slide above 60 fps, so cap it with `DXVK_FRAME_RATE=60` for now.
- Settings live in `drive_c/users/<user>/AppData/Local/Lucasarts/LEGO Star Wars II/nuconfig.txt`; the game rewrites
  it on exit, so edit it with the game closed.

## How the widescreen fix works (short version)

- The game has three aspect modes: 4:3, 16:9 and 16:10, each with a fixed camera aspect (0.75, 0.5625, 0.625).
  The camera setup `FUN_004c1900` runs every frame. In 16:9 mode the value 9/16 is replaced by the real
  height / width.
- The HUD is drawn with a fixed 16:9 projection, so it stays a centered 16:9 layout. Two things did not follow:
  - text is placed in fractions of the real screen width: its x is scaled by (16/9) / ratio;
  - the "fly to the counter" effect computes its start point and size with the world camera: start x and size
    are scaled by ratio / (16/9);
  - icons placed next to a text use the measured text width, which is scaled the same way.

Details, addresses and how each one was found are in [docs/RESEARCH.md](docs/RESEARCH.md).

## Credits

- [SagaTweaks](https://github.com/rootBrz/SagaTweaks) by rootBrz: its aspect-ratio work in The Complete Saga was
  the map for finding the same code in LEGO Star Wars II. No SagaTweaks code is included.
- Tools: Ghidra, capstone, gdb, Linux `perf`.

## License

GPL-3.0-only, see [LICENSE](LICENSE). LEGO, Star Wars and the game belong to their respective owners. This
repository contains no game files.
