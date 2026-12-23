# Metro Vice '94 — playable baseline

This is a native Windows OpenBOR game module, not a browser game. The OpenBOR executable starts with its normal title menu; start the one-player Street game to enter the stage.

## Source code

The game's editable source is in this folder:

- `data\levels\` and `data\chars\`: OpenBOR stage and character definitions.
- `tools\generate_assets.py`: original pixel art, menu font, synthesized background music, and sound effects.
- `tools\patch_openbor_controls.py`: applies the default keyboard mapping and pause-menu behavior to the OpenBOR checkout and existing settings.
- `tools\build-dev.bat` and `tools\run-dev.bat`: build and launch scripts.

The OpenBOR engine source is a separate checkout, not copied into this game folder. By default, `build-dev.bat` looks for it in the `openbor` directory beside this project. Set `OPENBOR_SOURCE` to the checkout directory if it is elsewhere.

This folder's `.gitignore` excludes generated engine/build files, the packaged PAK, and local save/log/screenshot data. The source definitions and asset generator remain in the project.

## Play

Double-click `tools\run-dev.bat` or run it from this folder. At the title prompt, press Enter or P; then choose **Start Game** with W/S and confirm with Enter or P. The default keyboard controls are:

- W/A/S/D: move up/left/down/right; W/S also choose menu items
- P: punch; press repeatedly for the three-hit combo
- K: kick
- J: jump; jump and press P for a jump attack
- Enter: confirm menu choices and pause
- Escape: pause during a stage; press Escape again to resume
- Alt+F4: close the game

Menus render selected text in the normal light font and use a flashing yellow outline instead of black text. During a stage, Escape opens the pause menu with **Resume**, **Restart Stage**, **Quit to Title**, and **Exit Game**. W/S changes the selection, and Enter or P confirms. The stage ends when Vic reaches the illuminated EXIT sign after clearing the street waves. The OpenBOR menu lets you configure a controller if one is connected.

## Rebuild on the development machine

Run `tools\build-dev.bat`, then `tools\run-dev.bat`. The build script regenerates the original PNG art, builds the pinned OpenBOR checkout in `build-m0`, creates a PAK32 module with `borpak`, and copies the engine and its license into `OpenBOR\`.

Before building, set `OPENBOR_SOURCE` to the OpenBOR checkout directory if it is not in the default sibling `openbor` directory. The checkout needs its `build-m0` Ninja configuration.

Character, stage, font, music, and sound effects are generated locally by `tools\generate_assets.py`; no third-party game art, music, or sound is included. The title menu has a looping background track, and the stage has its own loop. OpenBOR's BSD-3-Clause engine license notice is distributed as `OpenBOR\LICENSE.OpenBOR.txt`.

## Known limits

This is a first playable prototype: no controller has been verified, and the generated pixel art and synthesized audio are intentionally rough. Steamworks, final packaging, remapping, and Steam Deck support are out of scope.
