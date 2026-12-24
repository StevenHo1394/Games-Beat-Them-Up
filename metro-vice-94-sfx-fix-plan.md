# Metro Vice '94 — SFX fix plan

Baseline: public `main` at `90ca2d0` (v0.1.7, 2026-12-24). Ho's verdict on the current sound effects: "shit". This plan replaces guesswork with measured loudness targets and auditionable candidates. Ho judges by ear; no sound is "fixed" because a script generated it.

## What is actually wrong (measured)

All 19 SFX are procedural synth tones from `make_sound_effects()` in `tools/generate_assets.py`: single sine sweeps plus noise, and formant-sweep "voices" for KO. Measured on the committed WAVs (22050 Hz mono):

| Sound | Duration | Peak | RMS | Problem |
| :--- | :--- | :--- | :--- | :--- |
| `runner_ko.wav` | 0.54s | 0.80 | 0.588 | Saturated, far louder than the mix |
| `bruiser_ko.wav` | 0.78s | 0.80 | 0.555 | Same |
| `enforcer_ko.wav` | 0.61s | 0.80 | 0.552 | Same |
| `warlord_ko.wav` | 0.88s | 0.80 | 0.520 | Same |
| `beat1.wav` (hit) | 0.18s | 0.80 | 0.129 | Loudest non-KO sound |
| `fall.wav` | 0.32s | 0.35 | 0.097 | |
| `punch.wav` (swing) | 0.16s | 0.30 | 0.085 | |
| Everything else | 0.09–0.50s | 0.09–0.15 | 0.028–0.054 | Quiet sine blips |

Root causes in code:

- KO moans run through `tanh(... * 2.2) * envelope * 1.7` — deliberate heavy compression/saturation. RMS 0.52–0.59 is roughly 4–10× the rest of the game. They will blast over music and every other effect.
- Non-KO effects are one sine sweep each. A sine sweep reads as a test tone/beep, not as a punch, jump, or pickup. Only `beat1.wav` is layered (thump + smack + noise crack), which is why it is the least bad.
- Only 8 of 19 sounds are referenced by game data (`beat1`, `punch`, `fall`, `jump`, 4× KO). The other 11 (`1up`, `beep`, `beep2`, `bike`, `block`, `get`, `go`, `indirect`, `money`, `pause`, `timeover`) are presumably OpenBOR engine-default names; confirm which the engine actually plays before spending effort on them.

## Decisions

- **Mix hierarchy:** Both Stage 1 and title music sit beneath combat effects. Stage 1 and remix target 0.45 peak; combat SFX target 0.65 peak, KO voices 0.55 peak, and UI/pickup sounds 0.45 peak. SFX must remain audible over the stage music without masking it.
- **Loudness target for every SFX:** combat peak 0.65, RMS 0.08–0.16; KO peak 0.55, RMS 0.10–0.16; UI/pickup peak 0.45, RMS 0.05–0.10. No `tanh` drive above 1.2, no post-gain above 1.0.
- **WAV normalization:** change `write_wav()` so it is not an unconditional 0.80 peak normalizer. Support explicit category peak and RMS targets, scale by the smaller required gain so neither target is exceeded, and clamp PCM samples without clipping. Music continues to use its own gain and must not inherit SFX normalization.
- **Layer, don't sweep.** Every combat sound gets at least two layers: a transient (noise burst or click, <30 ms) plus a body (pitched thump/sweep with fast decay). UI sounds may stay simple but must not be bare sine: add a harmonic or a short noise tick.
- **KO voices:** first choice is a real recorded grunt/moans set — record originals or use CC0/public-domain samples with provenance recorded in `ASSETS.md`. If synthesis is kept, cut drive and gain to hit the loudness target and shorten: 0.35–0.55s, WARLORD longest. A quieter, shorter formant sweep is acceptable; the current saturated blast is not.
- **Sample rate:** generate at 44100 Hz if the pinned OpenBOR build plays it correctly (verify in game); otherwise keep 22050 Hz and say so. Do not silently ship a rate the engine resamples badly.
- **Ho audition gate:** deliver one audition WAV/MP3 per candidate set — each sound isolated, then in a short combat sequence over stage music — before committing. Ho picks or rejects by ear. Iterate on the audition, not on committed files.

## Tasks

### P0 — Fix the KO voices

- [ ] Bring all four KO sounds into target: peak ≤ 0.70, RMS 0.10–0.16, duration 0.35–0.55s (WARLORD up to 0.65s). Remove the `* 1.7` post-gain and reduce `tanh` drive, or replace with recorded/CC0 grunts.
- [ ] Keep the four voices distinguishable by pitch contour, not by loudness. WARLORD lowest and longest, RUNNER highest and shortest.
- [ ] Verify in game: one kill per enemy type, exactly one groan each, audible over music without masking the hit sounds. Note the result; attach the audition clip.

### P0 — Rebuild the combat core

- [ ] `punch.wav` (swing/whoosh): filtered noise sweep, fast attack, 0.12–0.18s. It is a swing, not an impact — no low thump.
- [ ] `beat1.wav` (hit impact): keep the layered approach, retune to peak ≤ 0.70 / RMS 0.10–0.16, and make three variants (`beat1/2/3.wav`) with slight pitch/decay differences, rotated via `hitfx` if the engine supports alternates; otherwise pick the best one. Repeated identical hits are a major cheapness cue.
- [ ] `fall.wav` (body hit floor): low thump + short noise scuff, 0.25–0.35s, RMS 0.08–0.12.
- [ ] `jump.wav`: short noise whoosh with rising filter, not a sine chirp, 0.15–0.22s.
- [ ] Add a distinct kick impact for KIRA's `freespecial` (currently reuses `punch`/`beat1`): heavier, lower than punch impact.

### P1 — UI and engine-default sounds

- [ ] Confirm which of the 11 unreferenced sounds the pinned OpenBOR engine actually plays (menu beep, pause, go, timeover, 1up, get, money, block, bike, indirect). Delete or keep-with-reason the ones it never plays; update `ASSETS.md` count via the smoke check.
- [ ] Redo the ones that play: menu move/confirm as short ticks with a harmonic, pause as a two-tone, `go` as a proper arcade sting. RMS 0.05–0.10, peak ≤ 0.50.

### P1 — Guard against regression

- [ ] Extend `tools/smoke_check.py`: for every `data/sounds/*.wav`, measure duration, peak, and RMS from PCM samples. Fail if duration is > 1.0s or if a combat file has peak > 0.65 or RMS outside 0.08–0.16, a KO file has peak > 0.55 or RMS outside 0.10–0.16, or a UI/pickup file has peak > 0.45 or RMS outside 0.05–0.10. Report file, category, and measured values. Add self-test fixtures for over-peaked and over-dense WAVs.
- [ ] `ASSETS.md`: record source/provenance for any recorded or CC0 sample (origin, licence, date). Procedural sounds stay listed as project-generated. SFX count must match disk (smoke check already enforces).

## Out of scope

- `remix.wav` is separate from the Stage 1 mix balance; `night_drive.wav` gain is part of this SFX mix fix.
- Voice acting, dialogue, or per-attack vocalisations for KIRA.
- Audio engine changes in OpenBOR beyond verifying sample-rate playback.

## Resubmission evidence

- [ ] New commit hash; list of sounds changed/added/deleted.
- [ ] Measured table for all SFX after the fix: duration, peak, RMS — every row inside target.
- [ ] Audition clip: each changed sound isolated, then a combat sequence over stage music including one KO per enemy type.
- [ ] `python tools\smoke_check.py` and `--self-test` PASS output, including the new loudness guard.
- [ ] Ho's ear verdict recorded plainly. If he still says shit, it is not done, whatever the numbers say.

## Build hygiene findings from coding-agent review (2026-12-24)

Two Medium findings verified against `90ca2d0`; fix them in the same update, since stale SFX files are exactly how deleted sounds survive into the PAK.

### OPENBOR_SOURCE override cannot be reused

`build-dev.bat` rejects a dirty override in `:prepare_override`, but the build itself patches the override in place (`patch_openbor_controls.py "%OPENBOR_SOURCE%" ...`), so every override build makes the next one fail until manually reset. That first in-place patch is redundant: the build then makes a shared temp clone, checks out the pin (discarding the override's working-tree edits), and patches the temp clone again.

- [ ] Remove the in-place patch of `%OPENBOR_SOURCE%`; patch only the disposable temp build clone. The settings-file mapping still happens via the temp-clone patch call.
- [ ] Keep the dirty-override rejection for genuinely dirty checkouts, and update the warning text/README: an override is now read-only input and stays clean across repeated builds.
- [ ] Acceptance: two consecutive builds with the same `OPENBOR_SOURCE` override succeed with no manual reset, and `git -C %OPENBOR_SOURCE% status --porcelain` is empty after both.

### Stale generated assets enter the PAK

`generate_assets.py` overwrites current outputs but never removes obsolete ones, and `build-dev.bat` packages the entire `data/` directory with borpak. Deleted/renamed assets (the old `ko_groan.wav` pattern) can survive locally and ship in the PAK; the smoke checker does not look for unreferenced files.

- [ ] Extend `tools/smoke_check.py`: fail on any file under `data/` that is neither referenced by game data nor on an explicit engine-default allowlist (the unreferenced engine sounds, fonts, title/logo screens), reporting the stale path. Add a self-test fixture with a stale file that must be caught.
- [ ] Generator pruning, if added, must be manifest-based: `generate_assets.py` records the files it generated and removes only previously-generated files no longer produced. Never blanket-delete unknown files in `data/`.
- [ ] Acceptance: plant a dummy `data/sounds/stale_test.wav`, smoke check fails naming it; remove it, smoke check passes; PAK contents list matches referenced + allowlisted files.
