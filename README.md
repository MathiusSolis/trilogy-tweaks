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
| Choosing the ratio in an `.ini` (`auto`, `16:9`, `16:10`, `21:9`, `32:9`, `W:H`) | Planned |
| Resolutions the game rejects (e.g. 3840x1080 falls back to a small mode) | To investigate |
| Cutscenes, title screen | To check |
| Frame rates above 60 without breaking physics or timers | Planned (large job, see SagaTweaks' frame-rate fixes) |

There is no `.asi` yet. The fixes were found and verified by patching the running game from Linux; the scripts
that do it are in `tools/research/`. The plan is one `.asi`, loaded by
[Ultimate ASI Loader](https://github.com/ThirteenAG/Ultimate-ASI-Loader) as `dinput8.dll` (the game imports
`DINPUT8.dll`).

## How the widescreen fix works (short version)

- The game has three aspect modes: 4:3, 16:9 and 16:10, each with a fixed camera aspect (0.75, 0.5625, 0.625).
  The camera setup `FUN_004c1900` runs every frame. In 16:9 mode the value 9/16 is replaced by the real
  height / width.
- The HUD is drawn with a fixed 16:9 projection, so it stays a centered 16:9 layout. Two things did not follow:
  - text is placed in fractions of the real screen width: its x is scaled by (16/9) / ratio;
  - the "fly to the counter" effect computes its start point and size with the world camera: start x and size
    are scaled by ratio / (16/9).

Details, addresses and how each one was found are in [docs/RESEARCH.md](docs/RESEARCH.md).

## Credits

- [SagaTweaks](https://github.com/rootBrz/SagaTweaks) by rootBrz: its aspect-ratio work in The Complete Saga was
  the map for finding the same code in LEGO Star Wars II. No SagaTweaks code is included.
- Tools: Ghidra, capstone, gdb, Linux `perf`.

## License

GPL-3.0-only, see [LICENSE](LICENSE). LEGO, Star Wars and the game belong to their respective owners. This
repository contains no game files.
