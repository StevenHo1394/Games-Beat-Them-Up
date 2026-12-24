# Metro Vice '94 — Delta Brief After `452c950`

**Baseline:** `StevenHo1394/Games-Beat-Them-Up` at commit `452c950f22b7fbae1375110b4f59a19e879f9309` (2026-12-24 01:53 HKT), checked 2026-12-24. This brief covers **only what remains**. Do not redo settled work.

## Already done — do not redo

- Pinned-fetch OpenBOR build with clean-tree/dirty-override guards.
- K kick via `anim freespecial`; duplicate `anim freespecial` removed in `452c950`.
- Hero/enemy death offsets corrected in `452c950`.
- Patcher idempotency guard fixed; default window scale 3× (960×720).
- Kunoichi hero, upgraded Bruiser/Enforcer, scaled Runner, WARLORD boss wave, left-side spawns, 99-second timer, title/stage music, arrow keys.

## Goal of this delta

Prove the current one-stage build is completable and enjoyable enough to justify further content. **No Stage 2, no new hero/enemy roster, no Steamworks, no final packaging** until the P0 gate passes and Ho gives a repeat-play verdict.

---

## P0 — Proof gate (must pass first)

The commit message claims `OpenBOR-x64.exe` and `MetroVice94.PAK` were built locally. That is a claim, not evidence. Supply evidence:

1. **Clean-clone build**
   - Clone the game repo into a fresh folder with no sibling OpenBOR checkout, no `vendor/openbor`, no `build-m0`, no PAK/executable/saves/logs.
   - Run only the documented build command. Record: game commit, OpenBOR pinned commit, exact command, machine/OS, and exact toolchain versions actually used (GCC, CMake, Ninja, Git executable path + version, Python).
   - Save the full build log. Build must succeed without manual pre-configuration.

2. **Fresh-settings controls**
   - Back up and remove/rename any existing `MetroVice94.cfg` before testing, so a saved keymap cannot mask a broken default.
   - Verify defaults: WASD **and** arrow keys move/navigate, P punch/three-hit combo, K kick standing, walking, and immediately after a punch, J jump, jump+P jump attack, Enter confirm/pause, Escape pause/resume, Alt+F4 close.
   - Verify the game opens at 960×720 on fresh settings.

3. **Three complete runs**
   - Complete the stage three times, including the WARLORD wave. Each run must follow this exact sequence: final wave cleared → Stage Complete screen → Hall of Fame/name entry or clean skip → responsive title screen → another run can be started from title.
   - A crash, frozen frame, direct exit to desktop, unexplained jump to title without Stage Complete, or a title screen that cannot start another run is a failure.
   - For each run, preserve a timestamped evidence folder **before** restarting, e.g. `evidence/run-YYYYMMDD-HHMMSS/`, containing the copied OpenBOR log, game/OpenBOR commits, build command, result, and — if anything fails — exact steps, exit code if available, and Windows Event Viewer / Windows Error Reporting details (faulting module, exception code, fault offset). Do not commit private machine paths or unrelated personal data.

4. **One uninterrupted video**
   - One continuous recording of a complete run: launch/title → start → depth movement → punch combo connecting → K kick → jump attack → left-side spawn → WARLORD wave → Stage Complete → Hall of Fame/skip → title → start another run briefly.
   - 60–90 seconds is a target, not a limit. Do not cut or speed up the recording to fit it.

5. **Crash status**
   - State plainly whether Ho's original reproducible end-of-stage crash still occurs. If fixed, name the root cause and the exact change that fixed it. “It did not crash this time” is not a root cause.
   - If any run crashes, stop, preserve evidence as above, and report before changing code. Do not hide a crash by deleting content or shortening the stage.

**P0 passes only when:** clean-clone build log + fresh-settings control check + three complete runs with evidence + one uninterrupted complete-run video are delivered, and Ho can launch and play unaided.

---

## P1 — Feel and consistency (after P0, or alongside if trivial)

1. **Animation in motion**
   - Most attacks currently reuse the idle frame plus one strike frame. Add distinct anticipation and recovery frames at minimum for hero attack1/2/3, K kick, and jump attack; then enemy attacks if time allows.
   - Deliver a short combat clip or contact sheets so Ho can judge motion, not stills. Screenshots alone do not close this item.

2. **Street-panel art mismatch**
   - Detailed sprites/title/background clash with flat procedural street panels and blank windows. Bring panels up to the same standard: readable original shop signs, lit windows with variation, props, and depth cues. No blank coloured rectangles as signs.
   - Keep the original 1990s anime/Final Fight vibe; do not copy Final Fight or any OpenBOR module art, names, layouts, or music.

3. **WARLORD attack2 must actually leap**
   - It is described as a “leaping double-fist slam” but `warlord.txt` has no leap movement. Either implement real forward/airborne movement with a readable telegraph and landing recovery, or rename it honestly as a stationary slam. Do not leave the description claiming movement the definition does not have.
   - Show it in the combat clip.

4. **Hero identity**
   - The hero sprite is now a kunoichi but is still named **VIC** in `vic.txt`, `models.txt`, and `levels.txt` (`skipselect VIC`). Rename consistently everywhere (display name, model registration, skipselect, README, any HUD/title text) or explain why VIC remains. A half-rename that breaks model loading is a failure; verify with a fresh launch.

5. **Balance data, not guesses**
   - Record for each of the three P0 runs: clear time, time remaining on the 99-second timer, deaths/continues, health remaining at WARLORD, and whether the timer or boss helpers caused any death.
   - Do not retune the timer, WARLORD health (180), or helper spawns on opinion alone. Present the data and a proposed change, if any, for Ho's playtest verdict. Ho's enjoyment and repeat-play decision are the gate, not a spreadsheet.

---

## P2 — Housekeeping before any Steam step

1. **Asset provenance register**
   - Add a register (e.g. `ASSETS.md`) listing every sprite sheet, background, font, music track, and sound: source/tool, date, licence or generation terms, and whether it is original, generated, or third-party.
   - Generated sprite sheets (hero, Bruiser, Enforcer, WARLORD) must name the generating tool and its commercial-use terms. “Generated locally” in the README is not sufficient for Steam.
   - Any asset with unknown provenance is flagged, not silently shipped.

2. **README accuracy**
   - Update controls to include arrow keys and the 960×720 default.
   - Update known-limits so it no longer describes current art/audio as rough placeholders if that is no longer true, and state plainly what is still missing: controller verification, Settings/remapping polish, co-op, direct-launch packaging.
   - README claims must match the entity definitions and the delivered evidence. If a feature is claimed, point to where it is defined and how it was tested.

---

## Out of scope for this delta

- Stage 2 or any new stage/hero/enemy/boss.
- Steamworks, Steam Direct fee, store page, achievements, cloud saves.
- Final/direct-launch packaging beyond what P0 needs to prove the build.
- Online co-op, Workshop, four-player co-op.
- Rewriting the engine or replacing OpenBOR.

## Resubmission checklist

Reply with:

- [ ] New commit hash and version label.
- [ ] Clean-clone build log + exact commands + toolchain versions.
- [ ] Fresh-settings control check result, control by control.
- [ ] Three complete-run evidence folders and their results.
- [ ] Link/file for the one uninterrupted complete-run video.
- [ ] Crash root cause and fix, or preserved crash evidence if it still occurs.
- [ ] Combat clip/contact sheets showing new animation frames and WARLORD attack2.
- [ ] Balance data table from the three runs.
- [ ] `ASSETS.md` provenance register and updated README.
- [ ] Remaining known issues, stated plainly.

Do not call this delta complete until Ho has played it unaided and said whether he wants another run.
