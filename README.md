# Metro Vice '94 — playable baseline

This is a native Windows OpenBOR game module, not a browser game. The OpenBOR executable starts with its normal title menu; start the one-player Street game to enter the stage.

## Source code

The game's editable source is in this folder:

- `data\levels\` and `data\chars\`: OpenBOR stage and character definitions.
- `tools\generate_assets.py`: original pixel art, menu font, synthesized background music, and sound effects.
- `tools\patch_openbor_controls.py`: applies the default keyboard mapping and pause-menu behavior to the OpenBOR checkout and existing settings.
- `tools\build-dev.bat` and `tools\run-dev.bat`: build and launch scripts.

The OpenBOR engine source is fetched by `build-dev.bat` into the ignored `vendor\openbor\` directory at the exact pinned commit. An `OPENBOR_SOURCE` override is available for an existing clean checkout of that same commit.

This folder's `.gitignore` excludes generated engine/build files, the vendored engine checkout, the packaged PAK, local evidence, and save/log/screenshot data. The source definitions and asset generator remain in the project.

## Play

Double-click `tools\run-dev.bat` or run it from this folder. At the title prompt, press Enter or P; then choose **Start Game** with W/S and confirm with Enter or P. The default keyboard controls are:

- W/A/S/D: move up/left/down/right; W/S also choose menu items
- P: punch; press repeatedly for the three-hit combo
- K: unassigned; a separate kick is not implemented yet
- J: jump; jump and press P for a jump attack
- Enter: confirm menu choices and pause
- Escape: pause during a stage; press Escape again to resume
- Alt+F4: close the game

Menus render selected text in the normal light font and use a flashing yellow outline instead of black text. During a stage, Escape opens the pause menu with **Resume**, **Restart Stage**, **Quit to Title**, and **Exit Game**. W/S changes the selection, and Enter or P confirms. The stage ends when Vic reaches the illuminated EXIT sign after clearing the street waves. The OpenBOR menu lets you configure a controller if one is connected.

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

Character, stage, font, music, and sound effects are generated locally by `tools\generate_assets.py`; no third-party game art, music, or sound is included. The title menu has a looping background track, and the stage has its own loop. OpenBOR's BSD-3-Clause engine license notice is distributed as `OpenBOR\LICENSE.OpenBOR.txt`.

## Known limits

This is a first playable prototype: no controller has been verified, and the generated pixel art and synthesized audio are intentionally rough. Steamworks, final packaging, remapping, and Steam Deck support are out of scope.
