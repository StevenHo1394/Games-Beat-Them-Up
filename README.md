# Metro Vice '94 — playable baseline

This is a native Windows OpenBOR game module, not a browser game. The OpenBOR executable starts at a 960×720 (3×) window with its title menu; start the one-player Street game to enter Stage 1 (**Night Run**) as **Kira**.

## Source code

The game's editable source is in this folder:

- `data\levels\` and `data\chars\`: OpenBOR stage and character definitions (`kira.txt`, `runner.txt`, `bruiser.txt`, `enforcer.txt`, `warlord.txt`).
- `tools\generate_assets.py`: synthesizes the 3D colour-graded fonts (`font*.png`), 144 BPM title music (`remix.wav`), 138 BPM Stage 1 BGM (`night_drive.wav`), sound effects, and 16-bit street panels (`street_panel*.png`), while preserving custom/generated sprite sheets and backdrops.
- `tools\patch_openbor_controls.py`: patches the pinned OpenBOR source for default keyboard controls (including arrow keys), 960×720 default window scale, pause menu, blurred centered Stage Complete tally, Hall of Fame high-score name entry, and removal of the unused `Load Game` menu item.
- `tools\smoke_check.py`: validates game data, referenced assets, stage progression, and selected documentation invariants without changing the worktree.
- `tools\build-dev.bat` and `tools\run-dev.bat`: build and launch scripts.
- `ASSETS.md`: asset provenance register covering all sprites, backgrounds, fonts, music, and sound effects.

The OpenBOR engine source is fetched by `build-dev.bat` into the ignored `vendor\openbor\` directory at the exact pinned commit. An `OPENBOR_SOURCE` override is available for an existing clean checkout of that same commit.

This folder's `.gitignore` excludes generated engine/build files, the vendored engine checkout, the packaged PAK, local evidence, and save/log/screenshot data.

## Play

Double-click `tools\run-dev.bat` or run it from this folder. At the **PRESS START** prompt, press `Enter` or `P`; then choose **Start Game** with `W`/`S` or the **Up/Down Arrow keys**, and confirm with `Enter` or `P`.

Default keyboard controls:

- `W`/`A`/`S`/`D` or **Arrow Keys**: move up/left/down/right and navigate menus
- `P`: punch; press repeatedly for the three-hit combo (`attack1` → `attack2` → `attack3`)
- `K`: high-impact roundhouse kick (`anim freespecial`)
- `J`: jump; jump and press `P` for a jump attack
- `Enter`: confirm menu choices and pause
- `Escape`: pause during a stage; press `Escape` again to resume
- `Alt+F4`: close the game

Menus render selected text with a flashing yellow outline. During a stage, `Escape` opens the pause menu with **Resume**, **Restart Stage**, **Quit to Title**, and **Exit Game**. A 99-second countdown timer (`settime 99`) runs during the stage; clearing all waves including the **WARLORD** boss wave transitions directly to the blurred, center-aligned **Stage Complete** score tally and **Hall of Fame** name entry (if Top 10) before returning to the title screen.

Stage completion is automatic after the final WARLORD wave; there is no EXIT entity to touch.

## Build and run

Requirements: Windows x64, MSYS2 UCRT64 with GCC, CMake 3.24 or newer, Ninja, and Git installed under the MSYS2 root; Python 3.9 or newer must be available as `python`. Install the MSYS2 packages `mingw-w64-ucrt-x86_64-gcc`, `mingw-w64-ucrt-x86_64-cmake`, `mingw-w64-ucrt-x86_64-ninja`, and `git`.

From the repository root, run:

```bat
set "MSYS2_ROOT=C:\msys64"
tools\build-dev.bat
tools\run-dev.bat
```

`MSYS2_ROOT` defaults to `C:\msys64`; set it to the MSYS2 installation root if installed elsewhere. The build script configures the OpenBOR Ninja build itself, including the UCRT64 `-liconv` link setting, and packages the module with `borpak`.

The script fetches OpenBOR from `https://github.com/DCurrent/openbor.git` at commit `541e59c5525b22f706c2d0260831fe07b7ab8b2e`. The repo-local `vendor\openbor\` checkout is disposable: each build resets it to the pin and removes its generated/untracked files, including `build-m0`. Do not keep local edits there. An `OPENBOR_SOURCE` override must already be at the exact pinned commit and have a clean worktree; the script will patch that override in place but will not reset or clean it.

For the Windows toolchain, the script builds from a disposable shared clone under `%TEMP%` so compiler/linker paths do not split at spaces in the project path. It removes that temporary checkout after packaging.

The baseline toolchain recorded for this build is MSYS2 UCRT64 GCC 16.2.0, CMake 4.5.2, Ninja 1.13.2, MSYS2 Git 2.56.1 (`%MSYS2_ROOT%\usr\bin\git.exe`), and Python 3.14.7. The build script prints the versions it uses on each run.

OpenBOR's BSD-3-Clause engine license notice is distributed as `OpenBOR\LICENSE.OpenBOR.txt`.

## Smoke check

From the repository root, run:

```bat
python tools\smoke_check.py
python tools\smoke_check.py --self-test
```

The project check is read-only and requires the generated assets to be present in the checkout. The self-test creates isolated temporary fixtures and does not change game data. To verify the OpenBOR patcher's idempotency without patching the real source checkout, also run:

```bat
python tools\smoke_check.py --openbor-source C:\path\to\clean\openbor
```

## Known limits

- One playable stage (`NIGHT_RUN`) with 5 waves including the `WARLORD` boss.
- No controller has been verified yet (keyboard defaults are tested; OpenBOR's built-in input menu can map a controller).
- In-game key remapping UI polish, co-op, Stage 2+, Steamworks, and direct-launch standalone packaging are not implemented yet.
