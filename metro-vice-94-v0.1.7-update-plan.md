# Metro Vice '94 — v0.1.7 update plan

Baseline checked: public `main` at `1de4852` ("updates", 2026-12-24 13:50 HKT), after v0.1.6 `661c21e`.

Scope: fix the four codebase findings below and add the smoke check that prevents them recurring. Do not add Stage 2, Steamworks, new enemies, or new mechanics in this update. KIRA's walk-cycle smoothness is a separate art task; do not regenerate her sheet here.

## Verified findings

1. **Dead EXIT path.** `data/models.txt` registers `know EXIT data/chars/exit.txt`, but `data/levels/night_run.txt` never spawns EXIT. `exit.txt` no longer has the old `subtype touch`, but the entity, registration and sprite are unused. README already describes automatic completion after the WARLORD wave.
2. **No project tests.** There is no test/smoke/check file in the repo. `tools/` contains only `build-dev.bat`, `run-dev.bat`, `generate_assets.py`, and the 1,045-line `patch_openbor_controls.py`.
3. **Duplicate KO groan definition in all four enemies.** RUNNER, BRUISER, ENFORCER and WARLORD each set `diesound data/sounds/ko_groan.wav` at line 7 and also play `sound data/sounds/ko_groan.wav` inside `anim death` (line 78; WARLORD line 103). Whether both fire audibly must be verified in game, but the duplicate definition should not remain.
4. **Stale asset count.** `ASSETS.md` says 15 SFX files; `data/sounds/` contains 16 WAV files. The extra one is `ko_groan.wav`, which `tools/generate_assets.py` does generate.

## Decisions (do not reopen without evidence)

- **Stage completion is automatic.** Clearing the final WARLORD wave goes directly to Stage Complete → Hall of Fame/skip → responsive title, with another run startable. This supersedes the earlier brief's "touch EXIT" acceptance flow. Do not resurrect the EXIT entity to satisfy the old brief.
- **One KO groan per enemy death.** Keep `diesound` as the single source; remove the `sound data/sounds/ko_groan.wav` line from `anim death`. Keep the `fall.wav` timing as is.
- **Smoke check is stdlib-only Python**, runnable on Windows with the documented Python 3.9+, no new dependencies, no network, and it must not mutate the working tree or the vendored OpenBOR checkout.

## Tasks

### Housekeeping — Remove the dead EXIT path

- [ ] Remove `know EXIT data/chars/exit.txt` from `data/models.txt`.
- [ ] Delete `data/chars/exit.txt` and `data/chars/exit/idle_0.png`.
- [ ] Prevent regeneration: remove the `make_exit()` call at the end of `tools/generate_assets.py` and delete the now-unused `make_exit()` function. After a full build, verify `data/chars/exit/` has not been recreated and `git status` shows no resurrected EXIT files.
- [ ] Remove the EXIT row from `ASSETS.md`; README already says automatic completion, confirm no other doc claims a touch-EXIT flow. Historical briefs in the repo root may stay, but add one line to the current README known-limits or stage description stating completion is automatic by design.
- [ ] Acceptance: full run still ends WARLORD wave → Stage Complete → Hall of Fame/skip → title → new run starts. Record this in the complete-run video required by the proof gate; a code-only claim is not acceptance.

### P0 — Add `tools/smoke_check.py` (the only P0 in this update)

One command from repo root: `python tools\smoke_check.py`. Exit 0 only if every check passes; print one line per failure with file and line, and a final PASS/FAIL summary. Checks:

- [ ] **Referenced assets exist.** Parse `data/models.txt`, `data/levels.txt`, `data/levels/*.txt`, and every `data/chars/*.txt`. Every path after `load`, `know`, `file`, `frame`, `sound`, `hitfx`, `diesound`, `background`, `panel`, and `music` must exist on disk. Handle `music data/music/night_drive 0` by trying the path as written and with `.wav` appended. For `panel`, check only operands that are asset paths: the level uses `panel data/bgs/street_panel.png none none`, and the literal `none` placeholders must not be treated as missing files.
- [ ] **Spawn names are registered.** Every `spawn <NAME>` in level files appears in `data/models.txt`; every registered model file exists; no registered model is never spawned unless it is the player or a hitflash (this check would have caught EXIT).
- [ ] **Stage progression shape.** In `night_run.txt`: `at` values are non-decreasing, each wave group ends with `wait`, exactly one `boss 1`, and `data/levels.txt` still ends the set with `next` after the single stage file.
- [ ] **No duplicate animation blocks.** Within each character file, each `anim <name>` appears at most once (this would have caught the old duplicate `anim freespecial`).
- [ ] **No duplicate KO audio.** Fail if a character file contains both `diesound <path>` and `sound <same path>` inside `anim death`.
- [ ] **Doc counts match disk.** Count `data/sounds/*.wav` and compare with the number stated in `ASSETS.md`; fail on mismatch so the count cannot go stale again.
- [ ] **Patcher idempotency (optional flag).** `python tools\smoke_check.py --openbor-source <path>`: copy only the five files `patch_openbor_controls.py` patches (`engine/sdl/control.h`, `engine/sdl/control.c`, `engine/openbor.h`, `engine/openbor.c`, `engine/source/gamelib/spriteq.c`) into a temp directory preserving relative paths, run the patcher twice against the copy with a temp settings file, and require the second run to change zero bytes. Never patch the real checkout during the check. Without the flag, print that this check was skipped, not passed.
- [ ] **Checker self-test.** Add temporary-fixture cases (built in a temp directory, never touching real game data) proving the checker accepts a valid fixture (PASS) and rejects, with the relevant file/line in the message: a missing referenced asset, an unregistered spawn, a registered-but-unused model, a duplicate `anim` block, a wrong SFX count in `ASSETS.md`, a stage-progression defect (e.g. decreasing `at` values or a missing `wait`), and duplicate KO audio (`diesound` plus the same path in `anim death`). Run via `python tools\smoke_check.py --self-test`; the valid fixture must pass and all seven defects must be caught for the self-test to pass.
- [ ] Wire it into the workflow: README gains a short "Smoke check" section with the exact commands. In `tools/build-dev.bat`, move asset generation and the no-flag smoke check ahead of `:prepare_vendor` / `:prepare_override`, so bad game data fails before any network fetch, vendor reset, or touching the engine checkout; stop on failure before engine patch/build/package. The checker itself stays read-only.
- [ ] Standalone use must work in a clean checkout without running the build first: every referenced asset, including `data/sounds/ko_groan.wav`, must be tracked in git (it currently is; keep it that way).

### P1 — Single KO groan

- [ ] In `runner.txt`, `bruiser.txt`, `enforcer.txt`, `warlord.txt`: delete the `sound data/sounds/ko_groan.wav` line inside `anim death`; keep line-7 `diesound`.
- [ ] Verify in game, one kill each of RUNNER, BRUISER, ENFORCER, WARLORD: exactly one groan per death, still timed with the KO, `fall.wav` still plays. Note the result in the resubmission; if `diesound` does not fire for any enemy type, report that evidence instead of silently restoring the duplicate.

### P1 — Asset register accuracy

- [ ] Change `ASSETS.md` SFX count from 15 to 16. The smoke check above keeps it correct afterwards.
- [ ] While there: confirm every other count/size claim in `ASSETS.md` still matches disk (sprite dimensions, panel size, music files). Fix or delete any claim that cannot be verified.

## Out of scope

- KIRA walk-cycle art (separate task: locked master upper body, six truly alternating poses, contact sheet + looping GIF judged before commit).
- Stage 2, co-op, controller verification, remapping UI, Steamworks, packaging changes.
- Rebalancing timer/boss; that needs complete-run data first.

## Resubmission evidence

- [ ] New commit hash and version label.
- [ ] `python tools\smoke_check.py` output showing PASS, the `--self-test` output showing the valid fixture passing and all seven fixture defects caught, plus the `--openbor-source` run showing patcher idempotency PASS (or a plain statement of why it could not run).
- [ ] One uninterrupted complete-run video: launch → combat → WARLORD wave → automatic Stage Complete → Hall of Fame/skip → title → new run starts. This also closes the EXIT-behaviour question with evidence.
- [ ] KO audio verification note for the four enemy types.
- [ ] Remaining known issues, stated plainly.
- [ ] **Proof-gate status, explicit:** v0.1.7 does not close the earlier end-of-stage crash proof gate and makes no crash-fix claim. The complete-run video above evidences stage-completion behaviour only. Closing that gate still requires three complete runs with separately preserved timestamped logs/evidence, as defined in the post-`452c950` delta brief; that is a separate submission.
