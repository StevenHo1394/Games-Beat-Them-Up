# Metro Vice '94 — v0.1.1 delta fix brief

Repository: https://github.com/StevenHo1394/Games-Beat-Them-Up  
Baseline reviewed: commit `683280b` (`v0.1.0`, 2026-12-23)

This is a delta brief only. Do not redo the whole plan. Fix the blockers below, prove the fixes with a complete playthrough, and report anything you cannot reproduce.

## P0 — Reproducible crash / stage cannot finish

Ho playtested v0.1.0 and reported:

> After I killed all the enemies and walked towards the middle of the screen, the game crashed. It happens every time.

Treat this as a release-blocking P0. The stage must be completable from launch to stage-clear/game-over without crashing, soft-locking, or requiring the player to guess where to stand.

### Expected end-of-stage result

Because v0.1.1 still has only one level, a successful completion is defined as this exact sequence:

1. Vic touches EXIT after the final wave.
2. Gameplay ends cleanly and the stage fades out.
3. The OpenBOR **Stage Complete** screen is shown. This has been verified against pinned OpenBOR commit `541e59c5525b22f706c2d0260831fe07b7ab8b2e`: in `engine/openbor.c`, `CMD_LEVELORDER_NEXT` sets `gonext = 1` on the previous level entry; after `playlevel()` succeeds, `gonext == 1` calls `showcomplete(current_stage)`, then `current_level++` moves past the only level and the set ends through Hall of Fame/title. It does not require a second stage file. Therefore add `next` immediately after `file data/levels/night_run.txt` in `data/levels.txt`, unless reproduction proves the pinned build behaves differently, in which case report the evidence instead of guessing.
4. The game then proceeds to Hall of Fame/name entry if the score qualifies, or skips it cleanly if it does not.
5. The game returns to the title/main menu with the process still alive and responsive. Starting another run from there must work.

A direct return to desktop, a frozen frame, an unexplained jump to title without Stage Complete, or a title screen that cannot start another run is a failure.

### Likely defect to check first

`data/chars/exit.txt` currently contains:

```text
name EXIT
type endlevel
subtype touch
```

In the pinned OpenBOR source, `player_think()` only sets `level_completed = 1` for an endlevel entity when its subtype is empty or `SUBTYPE_BOTH`. `SUBTYPE_TOUCH` is for touch items, not for completing an endlevel entity. With `subtype touch`, touching EXIT can mark the player as reached without completing the level. Because an endlevel entity exists, the normal “all enemies defeated” auto-completion path is also suppressed.

First fix to try:

```text
name EXIT
type endlevel
health 1
shadow 0
```

Remove `subtype touch`. Do not assume this alone explains the crash; reproduce the crash, inspect `OpenBOR/Logs/OpenBorLog.txt` and any Windows crash details, and identify the actual fault before closing the bug.

### Required investigation

1. Reproduce on the development machine from a clean build.
2. Record exact steps: final wave cleared, player position/direction, whether EXIT was visible, whether Vic touched EXIT, and whether the process exited, froze, or returned to title.
3. Preserve evidence separately for every run before restarting the game. Immediately copy `OpenBOR/Logs/OpenBorLog.txt` to a timestamped file such as `evidence/crash-YYYYMMDD-HHMMSS/OpenBorLog.txt`, because the next launch may overwrite it. In the same folder, record the game commit, OpenBOR commit, build command, exact reproduction steps, process exit code if available, and relevant Windows Event Viewer / Windows Error Reporting details (faulting module, exception code, and fault offset if shown). Do not commit private machine paths or unrelated personal data.
4. Check whether the crash happens:
   - when EXIT spawns at `at 1800`;
   - when Vic first touches EXIT;
   - after level completion begins;
   - when returning to title / hall of fame / next-level flow because the set contains only one level.
5. If removing `subtype touch` fixes completion but a crash remains, debug the transition separately. Do not hide it by deleting EXIT or making the stage auto-end without evidence.
6. Add a regression test or scripted smoke check if practical. At minimum, document a manual regression procedure.

### Acceptance criteria

- Kill all 10 enemies, walk to EXIT, touch it, and reach the exact Stage Complete → Hall of Fame/skip → title sequence defined above.
- No crash, freeze, soft-lock, or unexplained return to desktop.
- Repeat the complete run at least three times, preserving a separate timestamped log/evidence folder for each run.
- Provide one uninterrupted gameplay video of a complete run showing launch, combat, final wave, EXIT touch, Stage Complete, and return to title. Target 60–90 seconds, but do not cut or speed up the run merely to fit that target if a complete run takes longer.
- Attach or quote the relevant final section of the OpenBOR log from a successful run, plus the preserved crashing-run log used for diagnosis.
- State the root cause in the commit/PR description, not only “fixed crash”.

## P1 — K kick does not appear implemented

README says `K: kick`, and the control patch maps K to FIRE2. However, `data/chars/vic.txt` has no `anim freespecial`, `anim special`, or other obvious FIRE2 animation. The third combo hit may look like a kick, but that is not a separate K kick.

Either:

- implement a real K kick with distinct animation, hitbox, damage, recovery, sound, and enemy reaction; or
- remove the K-kick claim from README and controls until it exists.

Acceptance: test with a fresh OpenBOR settings file (back up and remove/rename the existing `MetroVice94.cfg` first) so a saved keymap cannot mask a broken default. With fresh settings, pressing K while standing, walking, and after a punch produces the documented behaviour without breaking the three-hit combo or jump attack. Also verify the documented WASD/P/K/J/Enter/Escape defaults from that fresh settings state.

## P1 — Make the repo buildable from a clean clone

The current build depends on a separate sibling OpenBOR checkout with `build-m0` already configured. A new machine cannot simply clone this repo and build.

Use the pinned-fetch approach for v0.1.1; do not add a submodule in this delta:

1. Canonical OpenBOR remote: `https://github.com/DCurrent/openbor.git`. `tools/build-dev.bat` must fetch OpenBOR into repo-local `vendor/openbor` if it is absent. Add `/vendor/openbor/` to `.gitignore` so the engine checkout can never be accidentally committed into the game repo. If clone/fetch fails, stop with a clear error naming the remote and destination; do not fall back to a sibling checkout or another OpenBOR version.
2. Treat `vendor/openbor` as a disposable build checkout. Before patching, reset it to exactly commit `541e59c5525b22f706c2d0260831fe07b7ab8b2e`, remove untracked build artifacts from that vendor checkout as needed, verify `git rev-parse HEAD` equals the pinned hash, and verify `git status --porcelain` is clean. Verifying HEAD alone is not enough because it does not catch uncommitted changes. Warn in README that local edits inside `vendor/openbor` will be discarded by the build.
3. Remove the silent sibling-checkout fallback. An explicit `OPENBOR_SOURCE` override is allowed only if the script verifies the same exact commit, verifies a clean tree before patching, reports the path/commit it is using, and clearly warns that the override checkout will be patched in place. If the override tree is dirty, stop and list the dirty files; do not reset or clean a user-supplied checkout. Merely finding a configured `build-m0` is not sufficient.
4. The script must configure `build-m0` itself when absent or stale, including the proven MSYS2 UCRT64 setting `-DCMAKE_C_STANDARD_LIBRARIES=-liconv`. It must not require a human to pre-configure Ninja files.
5. Applying `tools/patch_openbor_controls.py` must be idempotent and must fail loudly if the pinned source does not match the expected anchors. After patching, report which OpenBOR files were modified.
6. Record and document the verified toolchain. The Milestone 0 evidence was Windows 10 Pro 64-bit, MSYS2 UCRT64, GCC 16.2.0, CMake 4.5.2, and Ninja 1.13.2. It listed two Git installations (Windows Git 2.54.0 and UCRT64 Git 2.56.1); resolve that ambiguity by recording the exact `git` executable path and `git --version` actually used for the clean build. State the Python version used for `tools/generate_assets.py` and `tools/patch_openbor_controls.py`; if a different version is used, record it rather than claiming the Milestone 0 toolchain.
7. MSYS2 location must be configurable: default `MSYS2_ROOT=C:\msys64`, allow the user to override `MSYS2_ROOT`, derive `ucrt64\bin` and `usr\bin` from it, and fail with a clear message if the required tools are not found there. Do not hard-code only `C:\msys64` with no override.
8. Document prerequisites and exact commands in README. Verify from a clean clone in a clean temporary folder with no sibling `openbor` directory and no pre-existing `vendor/openbor`, `build-m0`, PAK, executable, saves, or logs.

## P2 — Visual quality floor for the next baseline

Do not add more stages yet. The current hero/enemies are the same block template recoloured, and the street is rectangle buildings with blank/pink signs. That proves the pipeline, but it does not meet Ho's 1990s anime / Final Fight-vibe quality bar.

For the next visual pass:

- Give Vic a readable silhouette, face/hair, clothing shapes, and distinct punch/kick/jump poses.
- Make Runner, Bruiser, and Enforcer visually distinct by body shape, clothing, hair/hat, stance, and attack silhouette — not palette swaps.
- Replace blank sign rectangles with readable original signs, storefronts, props, foreground/background depth, and street detail.
- Keep all art original. No copied Final Fight/OpenBOR module assets.
- Provide contact sheets and in-game screenshots at native resolution for Ho to judge.

## Do not expand scope yet

Until the crash is fixed and Ho can complete the stage:

- no Steamworks;
- no extra stages;
- no online co-op;
- no large roster;
- no final packaging work beyond what is needed to reproduce and test the bug.

## Resubmission evidence

Send Ho:

1. New commit hash and version.
2. Root cause of the crash and exact fix.
3. Build/run commands from a clean clone.
4. Controls, including verified K behaviour.
5. One uninterrupted complete playthrough video ending in Stage Complete and return to title; 60–90 seconds is a target, not a hard limit.
6. Preserved crashing-run evidence folder and successful-run OpenBOR log excerpt, kept separate per run.
7. Known issues that remain.
